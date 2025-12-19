from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

from django_ratelimit.decorators import ratelimit


from .forms import ReviewForm
from .models import Review


def _cookie_key(group, request):
    return request.COOKIES.get("client_id", "no-client-id")


@ratelimit(key=_cookie_key, rate="3/10m", block=True)  # 3 envíos cada 10 min por dispositivo
@require_http_methods(["GET", "POST"])
def public_home(request):
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("evaluaciones:gracias")
    else:
        form = ReviewForm()

    reviews = (
        Review.objects
        .filter(approved=True)
        .select_related("course")
        .order_by("-created_at")[:200]
    )

    return render(request, "public_home.html", {"form": form, "reviews": reviews})


def gracias(request):
    return render(request, "gracias.html")

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count
from django.http import HttpResponse
from django.utils.timezone import make_aware
from datetime import datetime
import csv

from .models import Course, Review


@staff_member_required
def dashboard(request):
    course_id = request.GET.get("course", "")
    date_from = request.GET.get("from", "")
    date_to = request.GET.get("to", "")
    approved = request.GET.get("approved", "")  # "", "1", "0"

    qs = Review.objects.select_related("course").all()

    if course_id:
        qs = qs.filter(course_id=course_id)

    if approved in ("0", "1"):
        qs = qs.filter(approved=(approved == "1"))

    if date_from:
        dt = make_aware(datetime.strptime(date_from, "%Y-%m-%d"))
        qs = qs.filter(created_at__gte=dt)

    if date_to:
        dt = make_aware(datetime.strptime(date_to, "%Y-%m-%d"))
        qs = qs.filter(created_at__date__lte=dt.date())

    stats = qs.aggregate(avg=Avg("rating"), total=Count("id"))

    per_course = (
        qs.values("course__name")
          .annotate(avg=Avg("rating"), total=Count("id"))
          .order_by("course__name")
    )

    return render(request, "dashboard.html", {
        "courses": Course.objects.order_by("name"),
        "selected_course": course_id,
        "date_from": date_from,
        "date_to": date_to,
        "approved": approved,
        "stats": stats,
        "per_course": per_course,
        "items": qs.order_by("-created_at")[:300],
    })


@staff_member_required
def approve_review(request, review_id: int):
    Review.objects.filter(id=review_id).update(approved=True)
    return redirect(request.META.get("HTTP_REFERER", "/dashboard/"))


@staff_member_required
def delete_review(request, review_id: int):
    Review.objects.filter(id=review_id).delete()
    return redirect(request.META.get("HTTP_REFERER", "/dashboard/"))


@staff_member_required
def export_csv(request):
    course_id = request.GET.get("course", "")
    date_from = request.GET.get("from", "")
    date_to = request.GET.get("to", "")
    approved = request.GET.get("approved", "")

    qs = Review.objects.select_related("course").all()

    if course_id:
        qs = qs.filter(course_id=course_id)

    if approved in ("0", "1"):
        qs = qs.filter(approved=(approved == "1"))

    if date_from:
        dt = make_aware(datetime.strptime(date_from, "%Y-%m-%d"))
        qs = qs.filter(created_at__gte=dt)

    if date_to:
        dt = make_aware(datetime.strptime(date_to, "%Y-%m-%d"))
        qs = qs.filter(created_at__date__lte=dt.date())

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="evaluaciones.csv"'

    w = csv.writer(resp)
    w.writerow(["fecha", "curso", "rating", "nombre", "comentario", "aprobada"])

    for r in qs.order_by("-created_at"):
        w.writerow([r.created_at.isoformat(), r.course.name, r.rating, r.display_name, r.comment, r.approved])

    return resp

