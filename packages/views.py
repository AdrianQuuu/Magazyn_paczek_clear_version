from rest_framework import generics
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.core.mail import EmailMessage
from django.conf import settings
from reportlab.pdfgen import canvas
from typing import Tuple
from io import BytesIO
import json

from .models import Package
from .serializers import PackageSerializer


def generate_utilization_pdf(package) -> BytesIO:
    """Generate PDF utilization document"""
    pdf_buffer = BytesIO()
    c = canvas.Canvas(pdf_buffer)
    c.setFont('Helvetica', 12)
    c.drawString(100, 750, "Dokument utylizacji paczki")
    c.drawString(100, 720, f"Numer Paczki: {package.tracking_number}")
    c.drawString(100, 700, f"Kurier: {package.courier}")
    c.drawString(100, 680, f"Data Utylizacji: {package.utilized_at.strftime('%Y-%m-%d %H:%M') if package.utilized_at else 'brak'}")
    c.drawString(100, 660, f"Numer Dokumentu: {package.utilized_dock}")
    c.drawString(100, 640, "Podpis osoby odpowiedzialnej: ______________________")
    c.showPage()
    c.save()
    pdf_buffer.seek(0)
    return pdf_buffer


def send_utilization_email(package, recipient_email: str = None) -> Tuple[bool, str]:
    """Send utilization document via email"""
    if not recipient_email:
        recipient_email = settings.DEFAULT_FROM_EMAIL
    
    try:
        pdf_buffer = generate_utilization_pdf(package)
        
        email = EmailMessage(
            subject=f"Dokument utylizacji paczki {package.tracking_number}",
            body=f"""Witaj,

Załączam dokument utylizacji paczki:

Numer Paczki: {package.tracking_number}
Kurier: {package.courier}
Numer Dokumentu: {package.utilized_dock}
Data Utylizacji: {package.utilized_at.strftime('%Y-%m-%d %H:%M')}

Pozdrawiam,
Magazyn Paczek""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email]
        )
        
        email.attach(
            f"utylizacja_{package.utilized_dock}.pdf",
            pdf_buffer.getvalue(),
            "application/pdf"
        )
        
        email.send(fail_silently=False)
        return True, "Email wysłany pomyślnie"
    except Exception as e:
        return False, f"Błąd wysyłania emaila: {str(e)}"


class PackageListCreateAPIView(generics.ListCreateAPIView):
    """List all packages or create a new one"""
    queryset = Package.objects.all().order_by("-created_at")
    serializer_class = PackageSerializer


def package_list(request):
    """Web UI for package list"""
    packages = Package.objects.all().order_by('-created_at')
    return render(request, 'packages/package_list.html', {'packages': packages})


def utilize_package(request, pk):
    """Utilize a single package and send email"""
    package = get_object_or_404(Package, pk=pk)

    if not package.utilized_at:
        package.utilized_at = timezone.now()
        package.save()
        package.generate_utilized_dock()
        send_utilization_email(package)
    
    pdf_buffer = generate_utilization_pdf(package)
    response = HttpResponse(pdf_buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="utylizacja_{package.utilized_dock}.pdf"'
    return response


@require_POST
def unload_package(request, package_id):
    """Mark package as unloaded"""
    package = get_object_or_404(Package, id=package_id)

    if package.unloading_date:
        return JsonResponse({"error": "Paczka została już rozładowana"}, status=400)
    
    rampa = request.POST.get("rampa")
    if not rampa:
        return JsonResponse({"error": "pole rampa jest wymagane"}, status=400)
    
    package.rampa = rampa
    package.unloading_date = timezone.now()
    package.save()

    return JsonResponse({
        "message": "Paczka rozładowana",
        "package_id": package.pk,
        "rampa": package.rampa,
        "unloading_date": package.unloading_date.strftime("%Y-%m-%d %H:%M"),
    })


@require_http_methods(["POST"])
def change_package_status(request, package_id):
    """Change status of a single package"""
    package = get_object_or_404(Package, id=package_id)
    
    try:
        data = json.loads(request.body)
        status = data.get("status")
    except json.JSONDecodeError:
        status = request.POST.get("status")
    
    valid_statuses = ["składowana", "wyjaśniona", "odesłana"]
    if not status or status not in valid_statuses:
        return JsonResponse(
            {"error": f"status musi być jednym z: {', '.join(valid_statuses)}"}, status=400
        )
    
    package.status = status
    package.save()
    
    return JsonResponse({
        "message": "Status zmieniony",
        "package_id": package.pk,
        "status": package.status,
    })


@require_POST
def batch_change_status(request):
    """Batch change status for multiple packages"""
    try:
        data = json.loads(request.body)
        package_ids = data.get("package_ids", [])
        status = data.get("status")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    valid_statuses = ["składowana", "wyjaśniona", "odesłana"]
    if not status or status not in valid_statuses:
        return JsonResponse(
            {"error": f"status musi być jednym z: {', '.join(valid_statuses)}"}, status=400
        )
    
    if not package_ids:
        return JsonResponse({"error": "package_ids nie może być pusta"}, status=400)
    
    updated = Package.objects.filter(id__in=package_ids).update(status=status)
    
    return JsonResponse({
        "message": f"Zaktualizowano {updated} paczek",
        "count": updated,
        "status": status,
    })


@require_POST
def batch_utilize(request):
    """Batch utilize multiple packages"""
    try:
        data = json.loads(request.body)
        package_ids = data.get("package_ids", [])
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if not package_ids:
        return JsonResponse({"error": "package_ids nie może być pusta"}, status=400)
    
    packages = Package.objects.filter(id__in=package_ids)
    updated_count = 0
    email_sent = 0
    
    for package in packages:
        if not package.utilized_at:
            package.utilized_at = timezone.now()
            package.save()
            package.generate_utilized_dock()
            updated_count += 1
            
            success, _ = send_utilization_email(package)
            if success:
                email_sent += 1
    
    return JsonResponse({
        "message": f"Utylizowano {updated_count} paczek, wysłano {email_sent} emaili",
        "count": updated_count,
        "emails_sent": email_sent,
    })


@require_POST
def send_utilization_email_endpoint(request, package_id):
    """Manually send utilization email"""
    package = get_object_or_404(Package, id=package_id)
    
    if not package.utilized_at:
        return JsonResponse(
            {"error": "Paczka nie została utylizowana - brak dokumentu"}, status=400
        )
    
    try:
        data = json.loads(request.body)
        recipient_email = data.get("email", settings.DEFAULT_FROM_EMAIL)
    except json.JSONDecodeError:
        recipient_email = settings.DEFAULT_FROM_EMAIL
    
    success, message = send_utilization_email(package, recipient_email)
    
    if success:
        return JsonResponse({
            "message": message,
            "package_id": package.pk,
            "tracking_number": package.tracking_number,
            "email": recipient_email
        })
    else:
        return JsonResponse({"error": message}, status=500)
