from django.shortcuts import render,redirect
from django.http import HttpResponse
from tasks.forms import TaskForm, TaskModelForm, TaskDetailsModelForm
from tasks.models import Task,TaskDetails,Project
from datetime import date
from django.db.models import Q,Count,Max,Min,Avg
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test,permission_required
from users.views import is_admin
from django.http import HttpResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic.base import ContextMixin
from django.views.generic import ListView
from django.views.generic import DetailView
from django.views.generic import CreateView,UpdateView



#Class Base View

class Greetings(View):
    greetings = "First "
    def get(self,request):
        return HttpResponse(self.greetings)
class HiGreetings(Greetings):
    greetings = "This Is Change"




def is_manager(user):
    return user.groups.filter(name='Manager').exists()
def is_employee(user):
    return user.groups.filter(name='Manager').exists()

@user_passes_test(is_manager, 'no-permission')
def manager_dashboard(request):

    type = request.GET.get('type','all')
  
    counts = Task.objects.aggregate(
        total=Count('id'),
        completed=Count('id',filter=Q(status="COMPLETED")),
        in_progress= Count('id',filter=Q(status="IN_PROGRESS")),
        pending =Count('id',filter=Q(status="PENDING")),
        )
        
    #retarving data
    base_query = Task.objects.select_related(
        'details').prefetch_related('assigned_to')

    if type == 'completed':
        tasks = base_query.filter(status="COMPLETED")
    elif type =='in_progress':
        tasks =base_query.filter(status="IN_PROGRESS")
    elif type == 'pending':
        tasks = base_query.filter(status="PENDING")
    elif type == 'all' :
        tasks = base_query.all()
    
       

    context = {
        "tasks" : tasks,
        "counts" :counts,
        "role" : "manager"
    }
    return render(request,"dashboard/manager-dashboard.html",context)

@user_passes_test(is_employee)
def employee_dashboard(request):
  
    return render(request, "dashboard/user-dashboard.html", )



@login_required
@permission_required("tasks.add_task", login_url='no-permission')
def create_task(request):
    # employees = Employee.objects.all()
    task_form = TaskModelForm()  # For GET
    task_detail_form = TaskDetailsModelForm()

    if request.method == "POST":
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailsModelForm(request.POST, request.FILES)

        if task_form.is_valid() and task_detail_form.is_valid():

            """ For Model Form Data """
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Created Successfully")
            return redirect('create-task')

    context = {"task_form": task_form, "task_detail_form": task_detail_form}
    return render(request, "dashboard/task_form.html", context)


#CBVS for Create Task

#Variable For list decorators 
create_task_decorators =[login_required, permission_required ("tasks.add_task", login_url='no-permission')]

class CreateTask(ContextMixin,LoginRequiredMixin,PermissionRequiredMixin,View):

    permission_required  ="task.add_task"
    login_url = 'sign-in'
    template_name = "dashboard/task_form.html"

    """
    0.Create Task
    1.LoginRequiredMixin
    2.PermissionRequiredMixin
    """
    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context ["task_form"] = kwargs.get('task_form',TaskModelForm())
        context ['task_detail_form'] = kwargs.get('task_detail_form',TaskDetailsModelForm())
        return context
    
    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailsModelForm(request.POST, request.FILES)
        if task_form.is_valid() and task_detail_form.is_valid():
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()
            messages.success(request, "Task Created Successfully")
            context = self.get_context_data(task_form = task_form,task_detail_form = task_detail_form)
            return render(request, self.template_name, context)



create_task_decorators =[login_required, permission_required ("tasks.add_task", login_url='no-permission')]
@method_decorator(create_task_decorators, name="dispatch")
class CreateTaskView(CreateView):
  
    template_name = "dashboard/task_form.html"
    model = Task
    form_class = TaskModelForm

    def get_context_data(self, **kwargs):
        self.object = None
        context = super().get_context_data(**kwargs)
        context ["task_form"] = kwargs.get('task_form',TaskModelForm())
        context ['task_detail_form'] = kwargs.get('task_detail_form',TaskDetailsModelForm())
        return context


    def post(self, request, *args, **kwargs):
        task_form = TaskModelForm(request.POST)
        task_detail_form = TaskDetailsModelForm(request.POST, request.FILES)
        if task_form.is_valid() and task_detail_form.is_valid():
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()
            messages.success(request, "Task Created Successfully")
            context = self.get_context_data(task_form = task_form,task_detail_form = task_detail_form)
            return render(request, self.template_name, context)



@login_required
@permission_required("tasks.change_task", login_url='no-permission')
def update_task(request,id):
    
    task = Task.objects.get(id=id)
    task_form = TaskModelForm(instance=task) 
    if task.details :

        task_detail_form = TaskDetailsModelForm(instance=task.details)

    if request.method == "POST":
        task_form = TaskModelForm(request.POST,instance=task)
        task_detail_form = TaskDetailsModelForm(request.POST, request.FILES, instance= task.details)

        if task_form.is_valid() and task_detail_form.is_valid():

            """ For Model Form Data """
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Updated Successfully")
            return redirect('update_task',id)

    context = {"task_form": task_form, "task_detail_form": task_detail_form}
    return render(request, "dashboard/task_form.html", context)

# class base update task

update_task_decarotors = [login_required, permission_required("tasks.change_task", login_url='no-permission')]

class UpdateTask(ContextMixin,LoginRequiredMixin,PermissionRequiredMixin,View):

    permission_required = 'tasks.change_task'
    login_url = 'no-permission'
  
    def get_context_data(self,id, **kwargs):
        context = super().get_context_data(**kwargs)
        task = Task.objects.get(id=id)
        context ['task'] = Task.objects.get(id=id)
        context ['task_form'] = kwargs.get('task_form',TaskModelForm(instance=task))
        context ['task_detail_form'] = kwargs.get('task_detail_form' , TaskDetailsModelForm(instance=task.details))
        return context
    def get(self, request, id, *args, **kwargs):
        context = self.get_context_data(id)
        return render(request, "dashboard/task_form.html", context)

    def post(self, request, id, *args, **kwargs):
        task = Task.objects.get(id=id)
        task_form = TaskModelForm(request.POST, instance=task)
        task_detail_form = None
        if task.details:
            task_detail_form = TaskDetailsModelForm(request.POST, instance=task.details)
        else:
            task_detail_form = TaskDetailsModelForm(request.POST)

        if task_form.is_valid() and task_detail_form.is_valid():
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Updated Successfully")
            context = self.get_context_data(id,task_form = task_form,task_detail_form = task_detail_form)
            return redirect('update_task', id=id)

update_task_decarotors = [login_required, permission_required("tasks.change_task", login_url='no-permission')]
@method_decorator(update_task_decarotors, name="dispatch")
class UpdateTaskView(UpdateView):
    model = Task
    form_class = TaskModelForm
    template_name = 'dashboard/task_form.html'
    context_object_name = 'task'
    pk_url_kwarg = 'id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['task_form'] = self.get_form()
        if hasattr(self.object, 'details') and self.object.details:
            context['task_detail_form'] = TaskDetailsModelForm(
                instance=self.object.details)
        else:
            context['task_detail_form'] = TaskDetailsModelForm()

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        task_form = TaskModelForm(request.POST, instance=self.object)

        task_detail_form = TaskDetailsModelForm(
            request.POST, request.FILES, instance=getattr(self.object, 'details', None))

        if task_form.is_valid() and task_detail_form.is_valid():

            """ For Model Form Data """
            task = task_form.save()
            task_detail = task_detail_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Updated Successfully")
            return redirect('update_task', self.object.id)
        return redirect('update_task', self.object.id)



@login_required
@permission_required("tasks.delete_task", login_url='no-permission')
def delete_task(request,id):
    if request.method == 'POST':
        task = Task.objects.get(id=id)
        task.delete()
        messages.success(request, 'Task Deleted Successfully')
        return redirect('manager-dashboard')
    else :
        messages.error(request, 'Something went wrong')
        return redirect('manager-dashboard')
    

@login_required
@permission_required("tasks.view_task", login_url='no-permission')
def view_task(request):
    projects = Project.objects.annotate(num_task=Count('task')).order_by('num_task')
    return render(request, "show_task.html", {"projects": projects})

project_decarotors = [login_required,permission_required("tasks.view_task", login_url='no-permission') ]
@method_decorator(project_decarotors, name="dispatch")
class ViewPorject(ListView):
    model = Project
    context_object_name = 'projects'
    template_name = 'show_task.html'

    def get_queryset(self):
        queryset = Project.objects.annotate(num_task=Count('task')).order_by('num_task')
        return queryset




@login_required
@permission_required("tasks.view_task", login_url='no-permission')
def task_details(request, task_id):
    task = Task.objects.get(id = task_id)
    status_choices = Task.STATUS_CHOICE

    if request.method == "POST":
        selected_status = request.POST.get('task_status')
        task.status = selected_status
        task.save()
        return redirect('task-details' , task.id)
    return render(request, 'task_details.html', {"task": task ,  'status_choices' : status_choices})
task_details_decorator = [login_required,permission_required("tasks.view_task", login_url='no-permission') ]
@method_decorator(task_details_decorator, name="dispatch")
class TaskDetail(DetailView):
    model = Task
    context_object_name = 'task'
    template_name = 'task_details.html'
    pk_url_kwarg = 'task_id'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context ['status_choices'] =Task.STATUS_CHOICE
        return context
    
    def post(self, request, *args, **kwargs):
        task = self.get_object()
        selected_status = request.POST.get('task_status')
        task.status = selected_status
        task.save()
        return redirect('task-details' , task.id)


@login_required
def dashboard(request):
    if is_manager(request.user):
        return redirect('manager-dashboard')
    elif is_employee(request.user):
        return redirect('user-dashboard')
    elif is_admin(request.user):
        return redirect('admin-dashboard')

    return redirect('no-permission')