from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import CaseSearchForm
from .models import CaseQueryLog
from .scraper import start_driver, get_captcha_image, submit_search_and_parse, ECOURTS_SEARCH_URL
import traceback
SEARCH_PAGE_URL = "https://kurnool.dcourts.gov.in/case-status-search-by-case-number/"

def home(request):
    if request.method == "GET":
        captcha_data = None
        try:
            driver = start_driver()
            driver.get(SEARCH_PAGE_URL)  # load the actual Kurnool page
            captcha_b64 = get_captcha_image(driver)
            captcha_data = f"data:image/png;base64,{captcha_b64}"

            # Quit driver after getting CAPTCHA image to free resources
            driver.quit()

        except Exception as e:
            messages.warning(request, f"Could not load CAPTCHA image: {e}")

        form = CaseSearchForm()
        return render(request, "court_app/search.html", {
            "form": form,
            "captcha_data": captcha_data
        })

    elif request.method == "POST":
        form = CaseSearchForm(request.POST)
        if form.is_valid():
            case_type = form.cleaned_data["case_type"]
            case_number = form.cleaned_data["case_number"]
            filing_year = form.cleaned_data["filing_year"]
            captcha = form.cleaned_data["captcha"]

            try:
                driver = start_driver()
                driver.get(SEARCH_PAGE_URL)

                # You can also add cookies here if needed
                cookies = None

                # Pass the Selenium driver instance here, NOT the URL string
                parsed, raw_html = submit_search_and_parse(
                    driver, case_type, case_number, filing_year, captcha, cookies=cookies
                )

                # Save the search result log
                CaseQueryLog.objects.create(
                    court="ecourts_district",
                    case_type=case_type,
                    case_number=case_number,
                    filing_year=filing_year,
                    raw_response=raw_html[:300000]
                )

                driver.quit()

                return render(request, "court_app/result.html", {
                    "parsed": parsed,
                })
            except Exception as e:
                full_error = traceback.format_exc()
                messages.error(request, f"Error fetching case: {e}\n\n{full_error}")
                return redirect("home")
        else:
            messages.error(request, "Invalid input, please check the form.")
            return redirect("home")






