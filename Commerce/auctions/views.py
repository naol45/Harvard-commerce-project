from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import User, Listing, Bid, Comment, Watchlist, CATEGORY_CHOICES 
from django.contrib.auth.decorators import login_required
from .forms import ListingForm, BidForm, CommentForm

def index(request):
    all_listings = Listing.objects.filter(is_active = True)
    return render(request, "auctions/index.html", {
        "all_listings": all_listings
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")

@login_required
def create_listing(request):
    if request.method == "POST":
        form = ListingForm(request.POST)
        
        if form.is_valid():
            new_listing = form.save(commit=False)
            new_listing.user = request.user
            new_listing.price = new_listing.starting_bid
            new_listing.save()
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/create_listing.html", {
                "form": form
            })

    else:
        form = ListingForm()
        return render(request, "auctions/create_listing.html", {
            "form": form
        })
    

def single_listing(request, pk):
    current_listing = get_object_or_404(Listing, pk=pk)
    current_bid = current_listing.starting_bid
    comment_form = CommentForm()
    comments = Comment.objects.filter(listing=current_listing)
    if current_listing.is_active:
        if request.user.is_authenticated:
            if request.user == current_listing.user and request.method == "GET":
                return render(request, "auctions/owner_view.html", {
                            "listing": current_listing,
                            "comment_form": comment_form,
                            "comments": comments
                        })
            else:
                if request.method == "POST":
                    form = BidForm(request.POST, initial={'listing_id': pk})
                    comment_form = CommentForm(request.POST, initial={'listing_id': pk})
                    if 'submit' in request.POST:
                        if form.is_valid():
                            new_bid= form.save(commit=False)
                            new_bid.listing = current_listing
                            new_bid.user = request.user
                            if current_bid > new_bid.amount:
                                return render(request, "auctions/single_listing.html", {
                                    "comment_form": comment_form,
                                    "form": form,
                                    "listing": current_listing,
                                    "message": "Bid must be higher than the current price",
                                    "comments": comments
                                })
                            else:
                                new_bid.save()
                                current_listing.starting_bid = new_bid.amount
                                current_listing.save()
                                return redirect("listing", pk=current_listing.pk)
                        else:
                            return render(request, "auctions/single_listing.html", {
                                "form": form,
                                "listing": current_listing,
                                "comment_form": comment_form,
                                "comments": comments
                            })
                    elif 'comment' in request.POST:
                        comment_form = CommentForm(request.POST, initial={'listing_id': pk})
                        if comment_form.is_valid():
                            new_comment= comment_form.save(commit=False)
                            new_comment.listing = current_listing
                            new_comment.user = request.user
                            new_comment.save()
                            return redirect('listing', pk=current_listing.pk)
                        else:
                            return redirect('listing', pk=current_listing.pk)
                    elif 'watchlist' in request.POST:
                        Watchlist.objects.create(user=request.user, listing=current_listing)
                        return render(request, "auctions/single_listing.html", {
                                "form": form,
                                "listing": current_listing,
                                "comment_form": comment_form,
                                "comments": comments,
                                "message": "Listing added to watchlist"
                            })
                else:
                    form = BidForm()
                    comment_form = CommentForm()
                    single_listing = Listing.objects.get(pk=pk)
                    return render(request, "auctions/single_listing.html", {
                        "listing": single_listing, 
                        "form": form,
                        "comment_form": comment_form,
                        "comments": comments
                    })
        else:
            return render(request, "auctions/guest_view.html", {
                    "message": "Please Log in to comment and bid on listings",
                    "listing": current_listing,
                })
    else:
        winning_bid = Bid.objects.filter(listing=current_listing).order_by('-amount', '-created_at').first()
        if request.user == winning_bid.user:
            return render(request, "auctions/owner_view.html", {
                    "message": "You are the winner of " + current_listing.title
                })
        else:
            return render(request, "auctions/owner_view.html", {
                    "message": "This listing is already closed"
                })

def close_bid(request, pk):
    current_listing = get_object_or_404(Listing, pk=pk)
    winning_bid = Bid.objects.filter(listing=current_listing).order_by('-amount', '-created_at').first()
    comment_form = CommentForm()
    comments = Comment.objects.filter(listing=current_listing)
    if current_listing.is_active:
        if request.method == "POST":
            current_listing.is_active = False
            current_listing.save()
            if winning_bid:
                winner = winning_bid.user.username
                return render(request, "auctions/owner_view.html", {
                        "message": "The Bid has been succusfully closed",
                        "message2": "And the winner is " + winner,
                        "listing": current_listing,
                        "comment_form": comment_form,
                        "comments": comments
                    })
            else:
                return render(request, "auctions/owner_view.html", {
                        "message": "The Bid has been succusfully closed",
                        "listing": current_listing,
                        "comment_form": comment_form,
                        "comments": comments
                    })
        else:
            return render(request, "auctions/owner_view.html", {
                    "listing": current_listing,
                    "comment_form": comment_form,
                    "comments": comments
                })
    else:
        if winning_bid:
            winner = winning_bid.user.username
            return render(request, "auctions/owner_view.html", {
                    "message": "The Bid is already closed",
                    "message2": "And the winner is " + winner,
                    "listing": current_listing,
                    "comment_form": comment_form,
                    "comments": comments
                })
        else:
            return render(request, "auctions/owner_view.html", {
                    "message": "The Bid is already closed",
                    "listing": current_listing,
                    "comment_form": comment_form,
                    "comments": comments
                })
    
@login_required
def watchlist(request):
    all_watchlist = Watchlist.objects.filter(user=request.user)
    if request.method == "POST":
        watchlist_pk = request.POST.get('watchlist_pk')
        item_to_remove = Watchlist.objects.get(pk=watchlist_pk, user=request.user)
        item_to_remove.delete()
        return HttpResponseRedirect(reverse("watchlist"))
    else:
        return render(request, "auctions/watchlist.html", {
            "all_watchlist": all_watchlist
        })

def catagories(request):
    return render(request, "auctions/catagories.html", {
        "catagories": CATEGORY_CHOICES 
    })

def catagory(request, catagory_name):
    all_listings = Listing.objects.filter(catagory=catagory_name)
    return render(request, "auctions/single_catagory.html", {
        "all_listings": all_listings,
        "catagory": catagory_name
    })

