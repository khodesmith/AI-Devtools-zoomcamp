from django.shortcuts import render,redirect, get_object_or_404
from django.views.generic import ListView
from django.views import View
from .models import Todo

class TodoListView(ListView):
    model = Todo
    template_name = "home.html"
    context_object_name = 'todos'

    def get_queryset(self):
        return Todo.objects.all().order_by('-created_at')
    
def create_todo(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        due_date = request.POST.get('due_date')

        if title:
            Todo.objects.create(
                title=title,
                description = description,
                due_date=due_date if due_date else None
            )
        return redirect('todo_list')
    return render(request, 'home.html')

def edit_todo(request, pk):
    todo= get_object_or_404(Todo, pk=pk)

    if request.method == "POST":
        todo.title = request.POST.get('title')
        todo.description = request.POST.get('description')
        due_date = request.POST.get('due_date')
        todo.due_date = due_date if due_date else None
        todo.save()
        return redirect('todo_list')
    
    return render(request, 'edit_todo.html', {'todo': todo})

def delete_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == 'POST':
        todo.delete()
        return redirect('todo_list')
    return render(request,'confirm_delete.html', {'todo': todo})

def toggle_resolve(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    todo.is_resolved =not todo.is_resolved
    todo.save()
    return redirect('todo_list')

# Create your views here.
