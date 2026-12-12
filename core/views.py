from django.shortcuts import render

PAGES_DIR = "qabul_uz_full_multipage_site"


def _page(template_name):
    def view(request):
        return render(request, f"{PAGES_DIR}/{template_name}")
    return view


home = _page("index.html")
directions = _page("directions.html")
direction_detail = _page("direction-detail.html")
universities = _page("universities.html")
university_detail = _page("university-detail.html")
track_detail = _page("track-detail.html")
subject_language = _page("subject-language.html")
subject_materials = _page("subject-materials.html")
exam_instructions = _page("exam-instructions.html")
exam_format = _page("exam-format.html")
result = _page("result.html")
prep_course = _page("prep-landing.html")