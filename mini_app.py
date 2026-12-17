from flask import Flask, render_template, request

from ai_summary import summarise

from main import get_company, check_risks, normalise_company_number

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    number = company = risks = error = postcode = ai_summary = None

    if request.method == "POST":
        number = normalise_company_number(request.form["number"])
        if number is None:
            error = "❌ Invalid company number format. Please enter 8 letters or digits, e.g. 00445790 or SC123456."
        else:
            try:
                company = get_company(number)
                if company is None:
                    error = "❌ Company not found"
                else:
                    risks = check_risks(company)
                    postcode = company.get("registered_office_address", {}).get("postal_code")
                    try:
                        ai_summary = summarise(company, risks)
                    except Exception as e:
                        print(f"AI summary failed: {e}")
            except Exception as e:
                error = f"API error: {e}"

    return render_template(
        "index.html", number=number, company=company, risks=risks,
        error=error, postcode=postcode, ai_summary=ai_summary
    )



if __name__ == "__main__":
    app.run(debug=True, port=5001)