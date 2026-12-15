"""
URL configuration for rota project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from schedule import views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('match', views.match_page, name="match_page"),
    path('schedule_editor/', views.schedule_editor, name="schedule_editor"),
    path('schedule/update/<int:schedule_id>/', views.update_schedule, name='update_schedule'),
    path('schedule/add/', views.add_schedule, name='add_schedule'),
    path('toggle_match/', views.toggle_match, name='toggle_match'),
    path('shift_block/', views.shift_block, name='shift_block'),
    path('shift_block_edit', views.shift_block_edit, name='shift_block_edit'),

    path('', views.index, name = "index"),
    path('clear', views.clear, name = "clear"),
    path('match_test/', views.match_test, name = "match_test"),
    path('create_rota/', views.create_rota, name = "create_rota"),
    path('create_schedule/<str:days>/<str:pup>/<int:start>/<int:end>/<str:flexible>', views.create_schedule, name = "create_schedule"),
    path('create_pup/<str:new_name>/<int:total_h>/<str:walk>/<str:bath>/<str:feed>/<str:pref>', views.create_pup, name = "create_pup"),
    path('create_staff/<str:name>/<int:contract>/<str:gender>/<int:weekend_on1>/<int:weekend_on2>', views.create_staff, name = "create_staff"),
    path('get_pups', views.get_pups, name = "get_pups"),
    path('get_pref', views.get_pref, name = "get_pref"),
    path('update_shift/<int:shift_id>/', views.update_shift, name='update_shift'),
    path('get_previous_day/<str:selected_day>/', views.get_previous_day, name = "get_previous_day"),
    path('edit_block_match/', views.edit_block_match, name='edit_block_match'),

]
