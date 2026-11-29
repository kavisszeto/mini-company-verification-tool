# Mini Company Verification Tool – UK KYB Checker

A Python web application that verifies UK-registered companies using public government data and flags basic risk signals. Users enter a Companies House company number, and the system retrieves the company's registration details, validates its registered office postcode, and highlights potential risks through a simple web interface.

[![Deploy to AWS Lambda](https://github.com/kavisszeto/mini-company-verification-tool/actions/workflows/deploy.yml/badge.svg)](https://github.com/kavisszeto/mini-company-verification-tool/actions/workflows/deploy.yml)
![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?logo=awslambda&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Container-2496ED?logo=docker&logoColor=white)
![AWS SAM](https://img.shields.io/badge/IaC-AWS%20SAM-232F3E?logo=amazonwebservices&logoColor=white)

### 🔗 [Live Demo - UK Company Verification Tool](https://yggymc2p5eghavleihmykmvu3m0azblg.lambda-url.eu-north-1.on.aws/)

Deployed on **AWS Lambda** (eu-north-1) as a serverless container, with automated CI/CD via **GitHub Actions**.

> The first request may take a few seconds (Lambda cold start); subsequent requests are fast.

<table>
  <tr>
    <th>Desktop</th>
    <th>Mobile</th>
  </tr>
  <tr>
    <td><img src="screenshots/aws-deployment/04-demo.gif" alt="Desktop demo" width="745"></td>
    <td><img src="screenshots/aws-deployment/04b-demo-mobile.gif" alt="Mobile demo" width="205"></td>
  </tr>
</table>

## Project Overview

Know Your Business (KYB) is the process businesses and financial platforms use to verify that a company is real, active, and legitimate before working with it. It is a core part of identity verification and anti-fraud compliance.

This project was developed to explore how KYB checks work in practice and to gain hands-on experience with REST API integration. The tool combines two data sources: company records from the official Companies House API, and postcode validation from postcodes.io. It applies a set of rule-based checks to flag companies that may require further review.

During testing, several entity types, such as overseas companies, UK branches of overseas companies, and registered overseas entities, were initially flagged incorrectly. The risk rules were then refined to reduce these false positives, and information notes were added to explain each special case.

The application can be used through a Flask web interface or as a command-line tool, with both versions sharing the same verification logic. The web version is containerised and deployed on AWS Lambda with automated CI/CD.

## Key Features

### 1. Company Lookup

- Search for any UK-registered entity by its Companies House company number.
- Retrieve the company name, status, incorporation date, and registered office postcode.
- Support company numbers with prefixes, including:

| Prefix       | Entity Type                                    |
| ------------ | ---------------------------------------------- |
| Digits only  | Companies registered in England and Wales      |
| `SC`         | Companies registered in Scotland               |
| `NI`         | Companies registered in Northern Ireland       |
| `FC`         | Overseas companies registered in the UK        |
| `BR`         | UK establishments (branches) of overseas companies |
| `OE`         | Registered overseas entities that own UK property |

- Display a clear message when a company number cannot be found.

### 2. Input Validation

- Remove spaces and convert input to uppercase (e.g. `sc 123456` → `SC123456`).
- Add leading zeros to numeric company numbers (e.g. `445790` → `00445790`).
- Accept only inputs of exactly 8 letters or digits, and reject anything else before an API request is made.
- Prevent unexpected input, such as `00445790/officers`, from being inserted into the API request URL.

### 3. Address Validation

- Extract the registered office postcode from the company record.
- Validate UK postcodes using postcodes.io.
- Skip the UK postcode check for entities registered outside the UK, as their addresses use foreign postal formats (e.g. a US ZIP code).

### 4. Rule-Based Risk Flagging

The system applies three risk rules to each company:

| Rule              | Condition                                        | Reason                                                                     |
| ----------------- | ------------------------------------------------ | -------------------------------------------------------------------------- |
| Company status    | Status is not `active`, `open`, or `registered`  | Dissolved, liquidated, or closed entities should not be trading.           |
| Company age       | Incorporated less than 6 months ago              | Newly registered companies have limited history and carry higher risk.     |
| Registered office | UK postcode is missing or invalid                | An unverifiable address may indicate inaccurate or fraudulent information. |

Valid statuses and non-UK entity types are stored in configurable lists (`VALID_STATUSES` and `NON_UK_TYPES`), so new cases can be supported without rewriting the rules.

### 5. Information Notes for Special Entity Types

Instead of being flagged as risks, the following entity types are shown with a blue information note:

| Entity Type                 | Note                                                                                  |
| --------------------------- | ------------------------------------------------------------------------------------- |
| Overseas company            | Registered outside the UK, so the UK postcode check is skipped.                       |
| UK establishment            | Status "Open" means the branch is currently trading.                                  |
| Registered overseas entity  | A non-UK entity that owns UK property and has declared its beneficial owners.         |

### 6. Web Interface

- Enter a company number and view the results on a single page.
- Display company details in a summary card.
- List each risk flag individually with a warning message.
- Change the page background according to the result: light green when no risks are found, and light yellow when risks are found.

### 7. Security and Error Handling

- Store the API key in **AWS Secrets Manager** in production, and in a local `.env` file (excluded from Git and the Docker image) for development.
- Validate user input before sending any API request.
- Set request timeouts to prevent the application from hanging if an API does not respond.
- Handle API errors without crashing the web interface.

## Technologies Used

**Application**

- **Programming Language:** Python
- **Web Framework:** Flask
- **Templating:** Jinja2
- **Frontend:** HTML, CSS
- **HTTP Client:** requests
- **APIs:** Companies House Public Data API, postcodes.io
- **Authentication:** HTTP Basic Authentication (API key)
- **Configuration:** python-dotenv (environment variables)
- **Input Validation:** Regular expressions (`re`)
- **IDE:** Visual Studio Code

**Cloud & DevOps**

- **Containerisation:** Docker (Python 3.12-slim, arm64)
- **Compute:** AWS Lambda (container image) with AWS Lambda Web Adapter
- **Production server:** Gunicorn (WSGI)
- **Infrastructure as Code:** AWS SAM / AWS CloudFormation
- **Container registry:** Amazon ECR
- **Secrets management:** AWS Secrets Manager
- **CI/CD:** GitHub Actions
- **Authentication for CI/CD:** IAM role with GitHub OIDC (no long-lived access keys)

## Application Structure

| File                   | Description                                                                                        |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| `main.py`              | Handles input validation, API requests, and risk-check logic. Can also be run as a command-line tool. |
| `mini_app.py`          | Flask web application that provides the user interface.                                            |
| `templates/index.html` | HTML template for the web page, including CSS styling.                                             |
| `test_connection.py`   | Quick test to confirm that both APIs can be reached.                                               |
| `requirements.txt`     | List of Python packages required by the project.                                                   |
| `Dockerfile`           | Packages the Flask app with Gunicorn and the Lambda Web Adapter into a container image.            |
| `.dockerignore`        | Keeps secrets (`.env`), virtual environments and build output out of the image.                    |
| `template.yaml`        | AWS SAM template defining the Lambda function, public Function URL and secret reference.           |
| `infra/github-oidc.yaml` | CloudFormation template for the GitHub OIDC provider and least-privilege deploy role.            |
| `.github/workflows/deploy.yml` | GitHub Actions pipeline that builds and deploys on every push to `main`.                   |

The project separates the verification logic (`main.py`) from the user interface (`mini_app.py` and `templates/index.html`). This allows the web version and the command-line version to reuse the same functions without duplicating code.

## Cloud Deployment (AWS)

The application is containerised and deployed to AWS Lambda using Infrastructure as Code, with a fully automated CI/CD pipeline.

### Architecture

```mermaid
flowchart LR
    User["User (browser)"] -->|HTTPS| URL["Lambda Function URL"]
    URL --> Lambda["AWS Lambda<br/>Flask + Gunicorn<br/>container image, arm64"]
    Lambda -->|REST| CH["Companies House API"]
    Lambda -->|REST| PC["postcodes.io"]
    SM[("AWS Secrets Manager")] -.->|API key| Lambda
    ECR[("Amazon ECR")] -.->|image| Lambda

    subgraph CICD ["CI/CD pipeline"]
        Push["git push to main"] --> GA["GitHub Actions"]
        GA -->|"OIDC, short-lived credentials"| Role["IAM deploy role"]
        GA -->|"sam build + sam deploy"| CFN["AWS SAM / CloudFormation"]
    end

    GA -->|push image| ECR
    CFN -->|create / update| Lambda
```

### Design Decisions

| Decision | Why |
|---|---|
| **AWS Lambda instead of EC2 / ECS** | Low, bursty traffic: Lambda scales to zero, so idle time costs nothing. ECS/Fargate would need an always-on task and a load balancer. |
| **Container image + Lambda Web Adapter** | Runs the existing Flask app on Lambda without rewriting it as a Lambda handler. The same image could move to ECS/Fargate later if traffic grows. |
| **Gunicorn instead of `app.run()`** | Flask's built-in server is for development only; Gunicorn is a production WSGI server. |
| **AWS SAM (Infrastructure as Code)** | The whole stack is defined in `template.yaml`, so it is version-controlled, reviewable and reproducible with one command. |
| **Secrets Manager for the API key** | The key is never committed to Git or baked into the image (`.env` is excluded by `.gitignore` and `.dockerignore`). |
| **GitHub OIDC instead of stored AWS keys** | GitHub Actions receives short-lived credentials per run. The trust policy only accepts this repository's `main` branch, matched on GitHub's immutable owner/repo IDs. |
| **Least-privilege deploy role** | The role can manage Lambda, ECR and CloudFormation, but can only manage IAM roles named `kyb-tool-*`, so it cannot change its own permissions. |
| **arm64 architecture** | Matches the development machine (Apple Silicon) and the ARM CI runner; Graviton-based Lambda is also cheaper per GB-second. |

### CI/CD Pipeline

Every push to `main` triggers `.github/workflows/deploy.yml`:

1. Check out code
2. Set up Python and AWS SAM CLI
3. Assume the IAM deploy role via **OIDC**
4. Log in to Amazon ECR Public and pre-pull base images
5. `sam build` – build the container image
6. `sam deploy` – push the image to ECR and update the stack via CloudFormation

Changes to documentation and screenshots only (`*.md`, `screenshots/`) do not trigger a deployment, and a `concurrency` group ensures only one deployment runs at a time.

### Deployment Evidence

| Step | Screenshot |
|---|---|
| Docker image built locally | ![Docker build](screenshots/aws-deployment/01-docker-build-success.png) |
| Container tested locally | ![Local test](screenshots/aws-deployment/02-local-test.png) |
| Live on AWS Lambda | ![Live demo](screenshots/aws-deployment/03-live-demo.png) |
| SAM deployment output | ![SAM deploy](screenshots/aws-deployment/05-sam-deploy-success.png) |
| CloudFormation change set (resources created from `template.yaml`) | ![Change set](screenshots/aws-deployment/06-sam-changeset.png) |
| GitHub Actions pipeline passing | ![GitHub Actions](screenshots/aws-deployment/07-github-actions-success.png) |

*AWS account IDs have been intentionally redacted.*

### Challenges and Solutions

| Problem | Cause | Solution |
|---|---|---|
| GitHub Actions could not assume the IAM role (`Not authorized to perform sts:AssumeRoleWithWebIdentity`) | GitHub's OIDC token `sub` claim now includes immutable IDs (`owner@id/repo@id`), which did not match the trust policy | Used CloudTrail to inspect the rejected token, then updated the trust policy to the new subject format |
| Image build failed in CI with `toomanyrequests: Data limit exceeded` | Anonymous pulls from `public.ecr.aws` are rate-limited, and GitHub-hosted runners share IP addresses | Authenticated to Amazon ECR Public and pre-pulled the base images before `sam build` |
| Deployment failed with change set status `OBSOLETE` | Two workflow runs deployed the same stack at the same time | Added a `concurrency` group so deployments queue instead of overlapping |

## Screenshots

Screenshots below demonstrate the main functions and interface of the application.

### Company with No Risks

<p align="center">
  <img src="screenshots/no-risk.gif" width="600">
</p>

An active, long-established company with a valid registered office postcode. No risk flags are raised, and the page background turns light green.

### Company with Risk Flags

<p align="center">
  <img src="screenshots/has-risk.gif" width="600">
</p>

A company in liquidation is flagged as a risk. Each triggered rule is listed with a warning message, and the page background turns light yellow.

### Overseas Entity

<p align="center">
  <img src="screenshots/overseas.gif" width="600">
</p>

A non-UK entity is shown with a blue information note. The UK postcode check is skipped, so the entity is not incorrectly flagged as a risk.

### Invalid Input and Company Not Found

<p align="center">
  <img src="screenshots/invalid-input.gif" width="600">
</p>

Input that does not match the company number format is rejected before any API request is made.

<p align="center">
  <img src="screenshots/not-found.gif" width="600">
</p>

When a valid company number does not exist in the Companies House register, an error message is displayed.

### Command-Line Version

<p align="center">
  <img src="screenshots/cli.gif" width="600">
</p>

The same verification logic can be run directly in the terminal.

## How to Run

Try the hosted version via the [Live Demo - - UK Company Verification Tool](https://yggymc2p5eghavleihmykmvu3m0azblg.lambda-url.eu-north-1.on.aws/), or follow the steps below to run it yourself.

### Prerequisites

- Python 3.10 or later
- A free Companies House API key
- Internet connection

### Set Up Locally

**1. Download or clone the repository**

Download the project files or clone this repository to your local machine.

**2. Create and activate a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows, use `venv\Scripts\activate` instead.

**3. Install the required packages**

```bash
pip install -r requirements.txt
```

**4. Get a Companies House API key**

- Register an account on the Companies House Developer Hub.
- Create a new application and select the **Live** environment.
- Create a **REST** API key.

**5. Create a `.env` file**

Create a file named `.env` in the project folder and add your API key:

```
COMPANIES_HOUSE_API_KEY=your_key_here
```

**6. Run the application**

Web interface:

```bash
python3 mini_app.py
```

Then open `http://127.0.0.1:5001` in your browser.

Command-line version:

```bash
python3 main.py
```

### Example Company Numbers for Testing

| Company Number | Expected Result                                  |
| -------------- | ------------------------------------------------ |
| `00445790`     | Active UK company with no risks                  |
| `03782379`     | Company in liquidation, flagged as a risk        |
| `FC035527`     | Overseas company with an information note        |
| `BR005889`     | UK establishment with an information note        |
| `OE031208`     | Registered overseas entity with an information note |
| `99999999`     | Company not found                                |

### Run with Docker

```bash
docker build -t kyb-tool .
docker run --rm -p 8080:8080 --env-file .env kyb-tool
```

Then open `http://localhost:8080`.

### Deploy to Your Own AWS Account

Prerequisites: AWS CLI, AWS SAM CLI and Docker.

```bash
# 1. Store the Companies House API key in Secrets Manager
aws secretsmanager create-secret \
  --name kyb-tool/companies-house-api-key \
  --secret-string "<your-api-key>"

# 2. Build and deploy
sam build
sam deploy --guided
```

The public URL is shown under **Outputs** (`FunctionUrl`) when the deployment finishes.

### Important Notes

- Never upload your `.env` file or share your API key publicly.
- The Companies House API allows up to 600 requests every five minutes.
- Port `5001` is used instead of Flask's default port `5000`, because macOS uses port `5000` for AirPlay Receiver.
- The risk rules are simplified for demonstration purposes and do not represent a complete KYB process.

## Possible Improvements

**KYB checks**
- Flag additional risk signals: proposed strike-off, overdue filings, insolvency history and disputed addresses
- Check officers and persons with significant control (PSC)
- Batch-check companies from a CSV file with a weighted risk score

**Engineering**
- Add automated tests (`pytest`) to the CI pipeline before deployment
- Add a staging environment with a branch + pull request workflow
- Put CloudFront and AWS WAF in front of the Lambda URL for rate limiting and a custom domain

## What I Learned

Through this project, I gained practical experience in:

- Integrating REST APIs: authentication, JSON handling and HTTP status codes
- Designing rule-based risk checks and refining them through testing to reduce false positives
- Validating input and cross-checking data from multiple sources
- Building a Flask and Jinja2 web app with business logic separated from the interface
- Containerising the app and deploying it to AWS Lambda with Infrastructure as Code (AWS SAM)
- Building a secure CI/CD pipeline with GitHub Actions, OIDC, Secrets Manager and least-privilege IAM, and debugging deployment issues with CloudTrail
- **Purpose:** Exploring Know Your Business (KYB) verification, REST API integration and serverless deployment on AWS
- **Last Updated:** November 2026 (AWS Lambda deployment and CI/CD added)

## Project Information

- **Project Type:** Personal Project
- **Purpose:** Exploring Know Your Business (KYB) verification and REST API integration
- **Completion Date:** November 2026

---

*This project was created by kavisszeto, with assistance from Claude in providing a tutorial (API integration, business verification concepts and AWS deployment).*
