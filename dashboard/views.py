from django.shortcuts import render
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from mongoengine.queryset.visitor import Q
from .models import Job, Client, Invoice, InventoryItem
import json
from datetime import datetime, timedelta
from bson import ObjectId

# ----------------- Utility: Generate Unique Job ID -----------------
def generate_job_id():
    year = datetime.now().year
    last_job = Job.objects(job_id__startswith=f"JOB-{year}").order_by("-job_id").first()

    if last_job:
        try:
            last_num = int(last_job.job_id.split("-")[-1])
        except:
            last_num = 0
        new_num = last_num + 1
    else:
        new_num = 1

    return f"JOB-{year}-{new_num:04d}"


# ----------------- Dashboard -----------------
def dashboard(request):
    total_jobs = Job.objects.count()
    completed_jobs = Job.objects.filter(status='Completed').count()
    urgent_jobs = Job.objects.filter(priority='Urgent').count()
    revenue = sum(inv.amount for inv in Invoice.objects(status='Paid'))
    completion_rate = round((completed_jobs / total_jobs) * 100, 2) if total_jobs else 0

    recent_jobs = Job.objects.order_by('-date')[:5]
    inventory_items = InventoryItem.objects.order_by('-last_order_date')[:4]

    context = {
        'total_jobs': total_jobs,
        'completed_jobs': completed_jobs,
        'urgent_jobs': urgent_jobs,
        'revenue': revenue,
        'completion_rate': completion_rate,
        'recent_jobs': recent_jobs,
        'inventory_items': inventory_items,
        'current_filter': request.GET.get('filter', 'all'),
        'search_query': request.GET.get('search', ''),
    }
    return render(request, 'dashboard/dashboard.html', context)


# ----------------- Jobs API -----------------
@csrf_exempt
def job_list_create_view(request):
    if request.method == 'GET':
        search = request.GET.get('search', '').strip()
        filter_option = request.GET.get('filter', '').strip()
        page = int(request.GET.get('page', 1))
        per_page = 10

        jobs = Job.objects

        if search:
            jobs = jobs.filter(
                Q(job_id__icontains=search) |
                Q(client__name__icontains=search) |
                Q(service_type__icontains=search)
            )

        now = datetime.now()
        if filter_option == 'today':
            start = datetime(now.year, now.month, now.day)
            end = start + timedelta(days=1)
            jobs = jobs.filter(date__gte=start, date__lt=end)
        elif filter_option == 'week':
            start = now - timedelta(days=now.weekday())
            start = datetime(start.year, start.month, start.day)
            end = start + timedelta(days=7)
            jobs = jobs.filter(date__gte=start, date__lt=end)
        elif filter_option == 'month':
            start = datetime(now.year, now.month, 1)
            end = datetime(now.year + 1, 1, 1) if now.month == 12 else datetime(now.year, now.month + 1, 1)
            jobs = jobs.filter(date__gte=start, date__lt=end)
        elif filter_option == 'completed':
            jobs = jobs.filter(status='Completed')
        elif filter_option == 'pending':
            jobs = jobs.filter(status='Pending')
        elif filter_option == 'in_progress':
            jobs = jobs.filter(status='In Progress')
        elif filter_option == 'urgent':
            jobs = jobs.filter(priority='Urgent')

        total = jobs.count()
        jobs = jobs.order_by('-date').skip((page - 1) * per_page).limit(per_page)

        jobs_list = [{
            'id': str(job.id),
            'job_id': job.job_id,
            'title': job.job_id,
            'client_name': job.client.name if job.client else "N/A",
            'service_type': job.service_type,
            'assigned_to': job.assigned_to,
            'scheduled_date': job.date.strftime('%Y-%m-%dT%H:%M') if job.date else '',
            'priority': job.priority,
            'status': job.status,
            'description': job.description or '',
        } for job in jobs]

        return JsonResponse({
            'success': True,
            'jobs': jobs_list,
            'total': total,
            'page': page,
            'per_page': per_page
        })

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            client_id = data.get('client_id')

            client = None
            if client_id:
                client = Client.objects(id=ObjectId(client_id)).first()

            job = Job(
                job_id=generate_job_id(),   # ✅ Always unique
                client=client,
                service_type=data.get('service_type'),
                assigned_to=data.get('assigned_to'),
                date=datetime.strptime(data.get('scheduled_date'), '%Y-%m-%dT%H:%M'),
                priority=data.get('priority', 'Medium').title(),
                status='Pending',
                description=data.get('description'),
            )
            job.save()

            return JsonResponse({
                'success': True,
                'id': str(job.id),
                'job_id': job.job_id
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return HttpResponseNotAllowed(['GET', 'POST'])


@csrf_exempt
def job_detail_view(request, job_id):
    try:
        job = Job.objects.get(id=ObjectId(job_id))
    except Job.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Job not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse({
            'success': True,
            'job': {
                'id': str(job.id),
                'job_id': job.job_id,
                'title': job.job_id,
                'client_name': job.client.name if job.client else "N/A",
                'service_type': job.service_type,
                'assigned_to': job.assigned_to,
                'scheduled_date': job.date.strftime('%Y-%m-%dT%H:%M') if job.date else '',
                'priority': job.priority,
                'status': job.status,
                'description': job.description or '',
            }
        })

    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
            client_id = data.get('client_id')

            if client_id:
                client = Client.objects(id=ObjectId(client_id)).first()
                job.client = client

            job.service_type = data.get('service_type', job.service_type)
            job.assigned_to = data.get('assigned_to', job.assigned_to)
            if data.get('scheduled_date'):
                job.date = datetime.strptime(data.get('scheduled_date'), '%Y-%m-%dT%H:%M')
            job.priority = data.get('priority', job.priority).title()
            job.status = data.get('status', job.status).title()
            job.description = data.get('description', job.description)
            job.save()

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    elif request.method == 'DELETE':
        job.delete()
        return JsonResponse({'success': True})

    return HttpResponseNotAllowed(['GET', 'PUT', 'DELETE'])


# ----------------- Clients API -----------------
@csrf_exempt
def client_list_create_view(request):
    if request.method == 'GET':
        search = request.GET.get('search', '').strip()
        page = int(request.GET.get('page', 1))
        per_page = 10

        clients = Client.objects
        if search:
            clients = clients.filter(name__icontains=search)

        total = clients.count()
        clients = clients.order_by('-name').skip((page - 1) * per_page).limit(per_page)

        clients_list = [{
            'id': str(c.id),
            'name': c.name,
            'email': c.email,
            'phone': c.phone,
            'client_type': c.client_type,
            'jobs_completed': c.jobs_completed,
            'last_job_date': c.last_job_date.strftime('%Y-%m-%d') if c.last_job_date else '',
        } for c in clients]

        return JsonResponse({
            'success': True,
            'clients': clients_list,
            'total': total,
            'page': page,
            'per_page': per_page
        })

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            full_name = f"{data.get('first_name', '')} {data.get('last_name', '')}".strip()

            client = Client(
                name=full_name,
                email=data.get('email'),
                phone=data.get('phone'),
                client_type=data.get('client_type', 'Residential').capitalize(),
                last_job_date=None,
                jobs_completed=0
            )
            client.save()
            return JsonResponse({'success': True, 'id': str(client.id), 'name': client.name})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return HttpResponseNotAllowed(['GET', 'POST'])



@csrf_exempt
def client_detail_view(request, client_id):
    try:
        client = Client.objects.get(id=ObjectId(client_id))
    except Client.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Client not found'}, status=404)

    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            client.name = data.get('name', client.name)
            client.email = data.get('email', client.email)
            client.phone = data.get('phone', client.phone)
            client.client_type = data.get('client_type', client.client_type).capitalize()
            client.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    elif request.method == 'DELETE':
        client.delete()
        return JsonResponse({'success': True})

    return HttpResponseNotAllowed(['PUT', 'DELETE'])


# ----------------- Invoices API -----------------
@csrf_exempt
def invoices_list_create_view(request):
    if request.method == 'GET':
        invoices = Invoice.objects.order_by('-issued_date').limit(20)
        invoices_list = [{
            'id': str(inv.id),
            'invoice_number': inv.invoice_number,
            'client_name': inv.client.name if inv.client else "N/A",
            'amount': inv.amount,
            'issued_date': inv.issued_date.strftime('%Y-%m-%d') if inv.issued_date else '',
            'due_date': inv.due_date.strftime('%Y-%m-%d') if inv.due_date else '',
            'status': inv.status,
        } for inv in invoices]
        return JsonResponse({'success': True, 'invoices': invoices_list})

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            client = Client.objects.get(id=ObjectId(data.get('client_id')))
            invoice = Invoice(
                invoice_number=data.get('invoice_number'),
                client=client,
                amount=float(data.get('amount')),
                issued_date=datetime.utcnow(),
                due_date=datetime.strptime(data.get('due_date'), '%Y-%m-%d'),
                status='Pending'
            )
            invoice.save()
            return JsonResponse({'success': True, 'id': str(invoice.id)})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return HttpResponseNotAllowed(['GET', 'POST'])


@csrf_exempt
def invoice_detail_view(request, invoice_id):
    try:
        invoice = Invoice.objects.get(id=ObjectId(invoice_id))
    except Invoice.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Invoice not found'}, status=404)

    if request.method == 'PUT':
        try:
            data = json.loads(request.body)
            invoice.invoice_number = data.get('invoice_number', invoice.invoice_number)
            invoice.amount = float(data.get('amount', invoice.amount))
            if data.get('due_date'):
                invoice.due_date = datetime.strptime(data.get('due_date'), '%Y-%m-%d')
            invoice.status = data.get('status', invoice.status).title()
            invoice.save()
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    elif request.method == 'DELETE':
        invoice.delete()
        return JsonResponse({'success': True})

    return HttpResponseNotAllowed(['PUT', 'DELETE'])
