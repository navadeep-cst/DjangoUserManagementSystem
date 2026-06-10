from django.shortcuts import render, redirect
from .forms import RegisterForm, PostForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import User, Group
from .models import Post
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash

# Create your views here.

@login_required(login_url="/login")  
def home(request):
    posts = Post.objects.all()

    view_count = request.session.get('view_count', 0)
    if request.method == "GET":
        
        
        # 2. Increment the session tracking variable
        view_count = view_count + 1
        
        # 3. Save it back into the encrypted session dictionary
        request.session['view_count'] = view_count

    if request.method == "POST":
        post_id = request.POST.get("post-id")
        user_id = request.POST.get("user-id")

        if post_id:
            post = Post.objects.filter(id=post_id).first()
            if post and (post.author == request.user or request.user.has_perm("main.delete_post")):
                post.delete()
                return redirect('home')

        elif user_id:
            user = User.objects.filter(id=user_id).first() 
            if user and request.user.is_staff:
                try:
                    default_group = Group.objects.get(name='default')
                    default_group.user_set.remove(user)
                except Group.DoesNotExist:
                    pass

                try:
                    mod_group = Group.objects.get(name='mod')
                    mod_group.user_set.remove(user)
                except Group.DoesNotExist:
                    pass
                
                return redirect('home')

    return render(request, 'main/home.html', {"posts": posts,"view_count": view_count}) 


@login_required(login_url="/login")  
@permission_required("main.add_post", login_url="/login", raise_exception=True)  
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False) 
            post.author = request.user
            post.save()
            return redirect("/home")  
    else:
        form = PostForm()  
    return render(request, 'registration/create_post.html', {"form": form})

@login_required(login_url="/login")
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save() #or request.user.save()
            update_session_auth_hash(request, form.user)
            return redirect("/home")
    
    if request.method == 'GET':
        form = PasswordChangeForm(user=request.user)
    return render(request, 'registration/change_password.html', {"form":form})


def sign_up(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # AUTOMATION FIX: Ensure 'default' group exists and add the user to it
            default_group, created = Group.objects.get_or_create(name='default')
            user.groups.add(default_group)
            
            login(request, user)
            return redirect('/home')
    else:
        form = RegisterForm()

    return render(request, 'registration/sign_up.html', {"form": form})