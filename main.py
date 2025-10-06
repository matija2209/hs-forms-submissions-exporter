import requests
import csv
from datetime import datetime
import time
import re
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
API_TOKEN = os.getenv("HUBSPOT_API_TOKEN")
if not API_TOKEN:
    raise ValueError("HUBSPOT_API_TOKEN not found in .env file")

BASE_URL = "https://api.hubapi.com"
HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}

# Output directory
OUTPUT_DIR = Path("exports")
OUTPUT_DIR.mkdir(exist_ok=True)

# MANUALLY ADD FORM GUIDs THAT DON'T SHOW UP IN THE API
ADDITIONAL_FORMS = [
    {
        "guid": "f5d75534-81cf-4daa-a8e2-ec847fd43704",
        "name": "#launch_contactform_id .elementor-form"
    },
    {
        "guid": "2dc57586-08ae-4d19-a88b-526eb174a593",
        "name": "#vendorcontactform .elementor-form, .elementor-form-waiting"
    },
    {
        "guid": "e8d08b4c-dd26-45db-96e1-5c83c0338f24",
        "name": "Additional Elementor Form"
    }
]


def get_all_forms():
    """Get all forms from HubSpot API + manually added ones"""
    url = f"{BASE_URL}/forms/v2/forms"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    forms = response.json()
    
    # Add manually specified forms
    forms.extend(ADDITIONAL_FORMS)
    
    print(f"\nAll form GUIDs found:")
    for form in forms:
        print(f"  - {form['guid']} | {form['name']}")
    
    return forms

def get_all_form_submissions(form_guid):
    """Get ALL submissions for a form with pagination"""
    all_submissions = []
    url = f"{BASE_URL}/form-integrations/v1/submissions/forms/{form_guid}"
    
    params = {"limit": 50}
    page = 1
    
    while True:
        response = requests.get(url, headers=HEADERS, params=params)
        response.raise_for_status()
        data = response.json()
        
        submissions = data.get("results", [])
        all_submissions.extend(submissions)
        
        print(f"    Page {page}: {len(submissions)} submissions (total: {len(all_submissions)})")
        
        # Check for next page
        paging = data.get("paging", {})
        next_info = paging.get("next", {})
        
        if next_info and "after" in next_info:
            params["after"] = next_info["after"]
            page += 1
            time.sleep(0.2)
        else:
            break
    
    return all_submissions

def extract_submission_data(submission):
    """Extract ALL fields dynamically"""
    data = {
        "submission_id": submission.get("conversionId"),
        "submitted_at": submission.get("submittedAt"),
        "page_url": submission.get("pageUrl")
    }

    for value_obj in submission.get("values", []):
        field_name = value_obj.get("name")
        field_value = value_obj.get("value")

        if field_name in data:
            data[field_name] = f"{data[field_name]}; {field_value}"
        else:
            data[field_name] = field_value

    return data

def sanitize_filename(form_name):
    """Convert form name to a valid filename"""
    # Remove special characters and replace spaces/dots with underscores
    clean_name = re.sub(r'[^\w\s-]', '', form_name)
    clean_name = re.sub(r'[\s.]+', '_', clean_name)
    # Remove leading/trailing underscores and limit length
    clean_name = clean_name.strip('_')[:100]
    return clean_name if clean_name else "unnamed_form"

def main():
    print("="*70)
    print("HUBSPOT FORM SUBMISSIONS EXTRACTOR")
    print("="*70)

    forms = get_all_forms()
    print(f"\nTotal forms to process: {len(forms)}\n")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    form_stats = []
    saved_files = []

    for idx, form in enumerate(forms, 1):
        form_guid = form.get("guid")
        form_name = form.get("name")

        print(f"\n[{idx}/{len(forms)}] {form_name}")
        print(f"GUID: {form_guid}")

        try:
            submissions = get_all_form_submissions(form_guid)

            form_stats.append({
                "form": form_name,
                "guid": form_guid,
                "count": len(submissions)
            })

            if submissions:
                # Extract all submission data for this form
                form_submissions = []
                for submission in submissions:
                    data = extract_submission_data(submission)
                    data["form_name"] = form_name
                    data["form_guid"] = form_guid
                    form_submissions.append(data)

                # Create filename for this form
                safe_name = sanitize_filename(form_name)
                filename = OUTPUT_DIR / f"{safe_name}_{timestamp}.csv"

                # Get all fields from this form's submissions
                all_fields = set()
                for submission in form_submissions:
                    all_fields.update(submission.keys())

                fieldnames = sorted(all_fields)

                # Save to CSV
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(form_submissions)

                print(f"    ✓ Saved {len(form_submissions)} submissions to: {filename}")
                saved_files.append({
                    "filename": filename,
                    "count": len(form_submissions)
                })
            else:
                print("    No submissions")

        except Exception as e:
            print(f"    ERROR: {e}")
            form_stats.append({
                "form": form_name,
                "guid": form_guid,
                "count": 0
            })

    # Summary
    print("\n" + "="*70)
    print("EXTRACTION COMPLETE")
    print("="*70)
    print("\nPer-form breakdown:")
    for stat in form_stats:
        print(f"  {stat['count']:>5} submissions | {stat['form']}")

    if saved_files:
        print(f"\n{len(saved_files)} CSV files created:")
        for file_info in saved_files:
            print(f"  - {file_info['filename']} ({file_info['count']} submissions)")

        total = sum(f['count'] for f in saved_files)
        print(f"\nTOTAL SUBMISSIONS EXPORTED: {total}")
        print("="*70 + "\n")
    else:
        print("\nNo submissions found\n")

if __name__ == "__main__":
    main()