from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
import json
import csv
import io
from datetime import datetime

from .models import Service, MaintenanceSchedule, Report

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


@login_required
def services(request):
    return render(request, 'services/services.html')


# ---------------------- SERVICES API ---------------------- #
@csrf_exempt
@require_http_methods(["GET", "POST"])
def services_api(request):
    if request.method == "GET":
        try:
            services = Service.objects.order_by("-created_at")
            services_data = [
                {
                    "id": str(service.id),
                    "name": service.name,
                    "description": service.description,
                    "category": service.category,
                    "type": service.type,
                    "price": service.price,
                    "time": service.time,
                    "rating": service.rating,
                    "popularity": service.popularity,
                    "status": service.status,
                    "requests": service.requests,
                    "created_at": service.created_at.isoformat(),
                }
                for service in services
            ]
            return JsonResponse({
                "success": True,
                "services": services_data,
                "total_count": len(services_data),
            })
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    elif request.method == "POST":
        try:
            data = json.loads(request.body)
            service = Service(
                name=data.get("name"),
                description=data.get("description"),
                category=data.get("category"),
                type=data.get("type"),
                price=data.get("price"),
                time=data.get("time"),
                rating=data.get("rating", 0.0),
                popularity=data.get("popularity", "medium"),
                status=data.get("status", "active"),
                requests=data.get("requests", 0),
            )
            service.save()

            return JsonResponse({
                "success": True,
                "service": {
                    "id": str(service.id),
                    "name": service.name,
                    "description": service.description,
                    "category": service.category,
                    "type": service.type,
                    "price": service.price,
                    "time": service.time,
                    "rating": service.rating,
                    "popularity": service.popularity,
                    "status": service.status,
                    "requests": service.requests,
                },
            })
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)


# ---------------------- SERVICE DETAIL API ---------------------- #
@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def service_detail_api(request, service_id):
    try:
        service = Service.objects.get(id=service_id)
    except Service.DoesNotExist:
        return JsonResponse({"success": False, "error": "Service not found"}, status=404)

    if request.method == "GET":
        return JsonResponse({
            "success": True,
            "service": {
                "id": str(service.id),
                "name": service.name,
                "description": service.description,
                "category": service.category,
                "type": service.type,
                "price": service.price,
                "time": service.time,
                "rating": service.rating,
                "popularity": service.popularity,
                "status": service.status,
                "requests": service.requests,
            },
        })

    elif request.method == "PUT":
        try:
            data = json.loads(request.body)
            for field in [
                "name",
                "description",
                "category",
                "type",
                "price",
                "time",
                "rating",
                "popularity",
                "status",
                "requests",
            ]:
                if field in data:
                    setattr(service, field, data[field])
            service.save()
            return JsonResponse({"success": True})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    elif request.method == "DELETE":
        service.delete()
        return JsonResponse({"success": True})


# ---------------------- MAINTENANCE API ---------------------- #
@csrf_exempt
@require_http_methods(["POST"])
def maintenance_api(request):
    try:
        data = json.loads(request.body)
        scheduled_date = datetime.fromisoformat(
            data.get("scheduled_date").replace("Z", "+00:00")
        )

        service = Service.objects.get(id=data.get("service_id"))

        maintenance = MaintenanceSchedule(
            service=service,
            customer_name=data.get("customer_name"),
            customer_phone=data.get("customer_phone"),
            customer_address=data.get("customer_address"),
            scheduled_date=scheduled_date,
            notes=data.get("notes", ""),
        )
        maintenance.save()

        return JsonResponse({"success": True, "maintenance_id": str(maintenance.id)})
    except Service.DoesNotExist:
        return JsonResponse({"success": False, "error": "Service not found"}, status=404)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


# ---------------------- REPORT GENERATION ---------------------- #
@csrf_exempt
@require_http_methods(["POST"])
def generate_report_api(request):
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []

        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            spaceAfter=30,
            textColor=colors.HexColor("#00c2a8"),
        )

        # Title & date
        elements.append(Paragraph("Plumbing Services Report", title_style))
        elements.append(Spacer(1, 12))
        elements.append(
            Paragraph(
                f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                styles["Normal"],
            )
        )
        elements.append(Spacer(1, 20))

        # Table
        services = Service.objects.all()
        data = [["Name", "Category", "Type", "Price", "Rating", "Requests", "Status"]]

        for service in services:
            data.append([
                service.name,
                service.category,
                service.type,
                service.price,
                str(service.rating),
                str(service.requests),
                service.status,
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#00c2a8")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 12),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ]))

        elements.append(table)
        doc.build(elements)
        buffer.seek(0)

        # Save report entry
        Report(
            report_type="services_summary",
            generated_by=str(request.user),
            parameters={"type": "services_summary"},
        ).save()

        response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="services-report.pdf"'
        return response

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ---------------------- EXPORT CSV ---------------------- #
def export_services_csv(request):
    try:
        services = Service.objects.all()
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="services-export.csv"'

        writer = csv.writer(response)
        writer.writerow([
            "Name",
            "Category",
            "Type",
            "Price",
            "Time",
            "Rating",
            "Popularity",
            "Status",
            "Requests",
            "Description",
        ])

        for service in services:
            writer.writerow([
                service.name,
                service.category,
                service.type,
                service.price,
                service.time,
                service.rating,
                service.popularity,
                service.status,
                service.requests,
                service.description,
            ])

        return response
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)
