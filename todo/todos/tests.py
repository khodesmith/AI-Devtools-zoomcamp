from django.test import TestCase, Client
from django.urls import reverse
from .models import Todo
from datetime import date, timedelta


class TodoModelTest(TestCase):
    """Test the Todo model"""
    
    def setUp(self):
        """Set up test data"""
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test Description",
            due_date=date.today() + timedelta(days=7)
        )
    
    def test_todo_creation(self):
        """Test that a todo can be created"""
        self.assertEqual(self.todo.title, "Test Todo")
        self.assertEqual(self.todo.description, "Test Description")
        self.assertFalse(self.todo.is_resolved)
    
    def test_todo_str_method(self):
        """Test the string representation of a todo"""
        self.assertEqual(str(self.todo), "Test Todo")
    
    def test_todo_default_resolved_status(self):
        """Test that new todos are not resolved by default"""
        new_todo = Todo.objects.create(title="Another Todo")
        self.assertFalse(new_todo.is_resolved)


class TodoViewsTest(TestCase):
    """Test the Todo views"""
    
    def setUp(self):
        """Set up test client and test data"""
        self.client = Client()
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test Description",
            due_date=date.today() + timedelta(days=7)
        )
    
    def test_todo_list_view(self):
        """Test that the todo list view loads correctly"""
        response = self.client.get(reverse('todo_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo")
    
    def test_create_todo(self):
        """Test creating a new todo"""
        response = self.client.post(reverse('create_todo'), {
            'title': 'New Todo',
            'description': 'New Description',
            'due_date': date.today() + timedelta(days=5)
        })
        self.assertEqual(response.status_code, 302)  # Redirect after creation
        self.assertTrue(Todo.objects.filter(title='New Todo').exists())
    
    def test_create_todo_without_title(self):
        """Test that creating a todo without a title fails gracefully"""
        initial_count = Todo.objects.count()
        response = self.client.post(reverse('create_todo'), {
            'title': '',
            'description': 'Description without title'
        })
        self.assertEqual(Todo.objects.count(), initial_count)
    
    def test_edit_todo_view(self):
        """Test that the edit todo view loads correctly"""
        response = self.client.get(reverse('edit_todo', args=[self.todo.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo")
    
    def test_edit_todo(self):
        """Test editing an existing todo"""
        response = self.client.post(reverse('edit_todo', args=[self.todo.pk]), {
            'title': 'Updated Todo',
            'description': 'Updated Description',
            'due_date': date.today() + timedelta(days=10)
        })
        self.assertEqual(response.status_code, 302)  # Redirect after edit
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Todo')
        self.assertEqual(self.todo.description, 'Updated Description')
    
    def test_delete_todo_view(self):
        """Test that the delete confirmation view loads correctly"""
        response = self.client.get(reverse('delete_todo', args=[self.todo.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Todo")
    
    def test_delete_todo(self):
        """Test deleting a todo"""
        todo_id = self.todo.pk
        response = self.client.post(reverse('delete_todo', args=[todo_id]))
        self.assertEqual(response.status_code, 302)  # Redirect after deletion
        self.assertFalse(Todo.objects.filter(pk=todo_id).exists())
    
    def test_toggle_resolve(self):
        """Test marking a todo as resolved and unresolved"""
        # Initially not resolved
        self.assertFalse(self.todo.is_resolved)
        
        # Mark as resolved
        response = self.client.post(reverse('toggle_resolve', args=[self.todo.pk]))
        self.assertEqual(response.status_code, 302)
        self.todo.refresh_from_db()
        self.assertTrue(self.todo.is_resolved)
        
        # Mark as unresolved
        response = self.client.post(reverse('toggle_resolve', args=[self.todo.pk]))
        self.assertEqual(response.status_code, 302)
        self.todo.refresh_from_db()
        self.assertFalse(self.todo.is_resolved)
    
    def test_todo_ordering(self):
        """Test that todos are ordered by creation date (newest first)"""
        Todo.objects.create(title="Second Todo")
        Todo.objects.create(title="Third Todo")
        
        response = self.client.get(reverse('todo_list'))
        todos = response.context['todos']
        
        self.assertEqual(todos[0].title, "Third Todo")
        self.assertEqual(todos[1].title, "Second Todo")


class TodoIntegrationTest(TestCase):
    """Integration tests for the complete TODO workflow"""
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
    
    def test_complete_todo_workflow(self):
        """Test the complete lifecycle of a todo"""
        # Create a todo
        response = self.client.post(reverse('create_todo'), {
            'title': 'Workflow Test Todo',
            'description': 'Testing complete workflow',
            'due_date': date.today() + timedelta(days=7)
        })
        self.assertEqual(response.status_code, 302)
        
        # Verify it exists
        todo = Todo.objects.get(title='Workflow Test Todo')
        self.assertIsNotNone(todo)
        
        # Edit the todo
        response = self.client.post(reverse('edit_todo', args=[todo.pk]), {
            'title': 'Updated Workflow Todo',
            'description': 'Updated description',
            'due_date': date.today() + timedelta(days=14)
        })
        todo.refresh_from_db()
        self.assertEqual(todo.title, 'Updated Workflow Todo')
        
        # Mark as resolved
        self.client.post(reverse('toggle_resolve', args=[todo.pk]))
        todo.refresh_from_db()
        self.assertTrue(todo.is_resolved)
        
        # Delete the todo
        self.client.post(reverse('delete_todo', args=[todo.pk]))
        self.assertFalse(Todo.objects.filter(pk=todo.pk).exists())