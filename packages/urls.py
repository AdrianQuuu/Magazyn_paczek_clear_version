from django.urls import path
from .views import (
    PackageListCreateAPIView,
    package_list,
    utilize_package,
    unload_package,
    change_package_status,
    batch_change_status,
    batch_utilize,
    send_utilization_email_endpoint,
)

urlpatterns = [
    path("packages/", PackageListCreateAPIView.as_view(), name="package-list-create"),
    path("packages/web/", package_list, name="package-list-web"),
    
    path("packages/<int:package_id>/utilize/", utilize_package, name="package_utilize"),
    path("packages/<int:package_id>/unload/", unload_package, name="package_unload"),
    path("packages/<int:package_id>/change-status/", change_package_status, name="change_status"),
    path("packages/<int:package_id>/send-email/", send_utilization_email_endpoint, name="send_email"),
    
    path("packages/batch-change-status/", batch_change_status, name="batch_change_status"),
    path("packages/batch-utilize/", batch_utilize, name="batch_utilize"),
]
