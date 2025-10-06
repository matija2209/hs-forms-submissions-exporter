# HubSpot Form Submissions Exporter

A Python script to export all form submissions from HubSpot to separate CSV files for each form.

## Features

- 📋 Fetches all forms from HubSpot API
- 📊 Exports submissions to separate CSV files per form
- 🔄 Handles pagination automatically
- 📁 Organized output in `exports/` directory
- 🔒 Secure credential management with `.env` file

## Prerequisites

- Python 3.7+
- HubSpot account with API access
- HubSpot API token (Private App token)

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd hs-forms-submissions
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file from the example:
```bash
cp .env.example .env
```

4. Add your HubSpot API token to `.env`:
```
HUBSPOT_API_TOKEN=your_actual_token_here
```

## Usage

Run the script:
```bash
python main.py
```

The script will:
1. Fetch all forms from your HubSpot account
2. Retrieve all submissions for each form
3. Export each form's submissions to a separate CSV file in the `exports/` directory

### Output

CSV files are saved in the `exports/` folder with the format:
```
exports/form_name_YYYYMMDD_HHMMSS.csv
```

## Configuration

### Manual Forms

If you have forms that don't appear in the API (e.g., Elementor forms), you can manually add them in `main.py`:

```python
ADDITIONAL_FORMS = [
    {
        "guid": "your-form-guid",
        "name": "Your Form Name"
    }
]
```

## Getting a HubSpot API Token

1. Go to your HubSpot account settings
2. Navigate to Integrations → Private Apps
3. Create a new private app
4. Enable the following scopes:
   - `forms` (read)
   - `forms-uploaded-files` (read)
5. Copy the generated token to your `.env` file

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
