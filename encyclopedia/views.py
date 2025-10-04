import markdown2
import random
from django.shortcuts import render, redirect
from django import forms

from . import util

class NewPageForm(forms.Form):
    title = forms.CharField(label="Title")
    content = forms.CharField(widget=forms.Textarea, label="Content (Markdown)")


def index(request):
    my_entries = { "entries": util.list_entries() }
    return render(request, "encyclopedia/index.html", my_entries)


def entry(request, title):
    my_message = { "message": f"Entry '{title}' not found." }
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", my_message)
    
    html_content = markdown2.markdown(content)
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })


def search(request):
    query = request.GET.get('q', '')
    entries = util.list_entries()
    
    if query.lower() in [e.lower() for e in entries]:
        return redirect('entry', title=query)
    
    results = [e for e in entries if query.lower() in e.lower()]
    
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })


def new_page(request):
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            
            if util.get_entry(title):
                return render(request, "encyclopedia/error.html", {
                    "message": f"Entry '{title}' already exists."
                })
            
            util.save_entry(title, content)
            return redirect('entry', title=title)
    else:
        form = NewPageForm()
    
    return render(request, "encyclopedia/new.html", {
        "form": form
    })


def edit_page(request, title):
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]
            util.save_entry(title, content)
            return redirect('entry', title=title)
    else:
        content = util.get_entry(title)
        if content is None:
            return render(request, "encyclopedia/error.html", {
                "message": f"Entry '{title}' not found."
            })
        
        form = NewPageForm(initial={
            'title': title,
            'content': content
        })
        form.fields['title'].widget = forms.HiddenInput()
    
    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "form": form
    })


def random_page(request):
    entries = util.list_entries()
    random_title = random.choice(entries)
    return redirect('entry', title=random_title)