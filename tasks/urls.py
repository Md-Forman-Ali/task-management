# from django.urls import path


# from tasks.views import show_task


# urlpatterns = [

#     path('show_task/',show_task)
# ]


from django.urls import path

from tasks.views import DeleteTask,EmployeeDashboard,create_task,view_task,task_details,dashboard,Greetings,HiGreetings,CreateTask,ViewPorject,TaskDetail,CreateTaskView,UpdateTaskView,ManagerDashboard

urlpatterns = [ 
        # path('manager-dashboard/',manager_dashboard,name="manager-dashboard"),
        # path('user-dashboard/',employee_dashboard, name='user-dashboard'),
        # path('create-task/',create_task, name='create-task'),
        # path("create-task/", CreateTask.as_view(), name="create-task"),
        path("create-task/", CreateTaskView.as_view(), name="create-task"),
        # path('view_task/',view_task,name='view_task'),
        path('view_task/',ViewPorject.as_view(),name='view_task'),
        # path('task/<int:task_id>/details/', task_details, name="task-details"),
        path('task/<int:task_id>/details/',TaskDetail.as_view(), name="task-details"),

        path('update_task/<int:id>/',UpdateTaskView.as_view(),name='update_task'),
        # path('delete_task/<int:id>/',delete_task,name='delete_task'),
        path('dashboard/', dashboard, name='dashboard'),
        path('greetings/',HiGreetings.as_view(greetings="how Good Day"), name='greetings'),

        path('manager-dashboard/',ManagerDashboard.as_view(),name="manager-dashboard"),
        path('user-dashboard/',EmployeeDashboard.as_view(), name='user-dashboard'),
        path('delete_task/<int:id>/',DeleteTask.as_view(),name='delete_task'),
        


]
    
