# Cloud Data Warehouse Onboarding Project

This project uses a Python script to automatically set up and populate a data warehouse in Google BigQuery with synthetic e-commerce data.

## Core Features
-   Automated table creation based on predefined schemas.
-   Generation of realistic, wide-row synthetic data using the Faker library.
-   Dependency-aware data loading to respect table relationships.
-   Configuration management using a `.env` file for security.

## Setup Instructions

1.  **Clone the repository.**
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure Environment:**
    -   Copy the `.env.example` file to a new file named `.env`.
    -   Fill in your Google Cloud Project ID, the path to your service account JSON key, and your BigQuery Dataset ID in the `.env` file.

## How to Run

Execute the main script from the project's root directory:
python main.py