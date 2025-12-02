import asyncio
import datetime
import json
import random
import string

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.db import transaction

from .models import UserUploadedFile
# from models import UploadedFile

def root_view(request):
    return render(request, 'pages/index.html', None)

def file_browser_view(request):
    return render(request, 'pages/files/browser.html', {
        'current_url': request.path,
    })

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('root')
        else:
            messages.error(request, 'Invalid credentials')

    return render(request, 'pages/login.html', None)

class RegisterForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super(RegisterForm, self).__init__(*args, **kwargs)

        self.fields['username'].widget.attrs.update({
            'class': 'rounded-lg border border-gray-700 p-2'
        })

        self.fields['password1'].widget.attrs.update({
            'class': 'flex-1 rounded-l-md border-l border-l-gray-700 border-y border-y-gray-700 p-2'
        })

        self.fields['password2'].widget.attrs.update({
            'class': 'flex-1 rounded-l-md border-l border-l-gray-700 border-y border-y-gray-700 p-2'
        })


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'pages/register.html', { 'form': form })

def logout_view(request):
    logout(request)
    return redirect('root')

def files_api(request, id = None):
    match request.method:
        case 'GET':
            startDate = datetime.datetime.fromisoformat(request.GET.get('startDate'))
            size = int(request.GET.get('size') or 25)

            data = list(UserUploadedFile.objects.filter(owner_id=request.user.id, upload_at__gte=startDate).order_by("upload_at").all()[:size].values('id', 'virtual_path', 'upload_at', 'size', 'type'))

            return JsonResponse(data, safe=False)

        case 'POST':
            try:
                for f in request.FILES.getlist('files[]'):
                    transformed_virtual_path = f.name + '_' + (''.join(random.choices(string.ascii_letters + string.digits, k=6)))

                    model_instance = UserUploadedFile(
                        physical_file=f,
                        virtual_path=transformed_virtual_path,
                        size=f.size or 0,
                        type='unknown',
                        owner=request.user,
                    )
                    model_instance.save()

                return HttpResponse(
                    json.dumps({'message': 'Upload success'}),
                    content_type='application/json',
                    charset='utf-8',
                    status=201
                )
            except Exception as e:
                return HttpResponse(
                    json.dumps({'message': 'Upload failed'}),
                    content_type='application/json',
                    charset='utf-8',
                    status=500
                )

        case 'DELETE':
            if id is None:
                return JsonResponse({ 'message': 'Missing ID.' }, safe=False, status=400)

            try:
                uploaded_file = UserUploadedFile.objects.filter(owner_id=request.user.id).get(id=id)
                uploaded_file.delete()

                return HttpResponse(status=204)
            except UserUploadedFile.DoesNotExist:
                return HttpResponse(status=404)

        case _:
            return HttpResponse(status=405)
