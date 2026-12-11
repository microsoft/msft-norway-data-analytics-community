# Contributing to Microsoft Norway Data & Analytics Community

Welcome! Thank you for contributing to our community repository. This document provides detailed guidelines to ensure smooth collaboration and prevent conflicts.

---

## 📋 Table of Contents

1. [Before You Start](#before-you-start)
2. [Getting Started](#getting-started)
3. [Your Folder Structure](#your-folder-structure)
4. [Content Guidelines](#content-guidelines)
5. [Submission Process](#submission-process)
6. [Code Standards](#code-standards)
7. [Documentation Standards](#documentation-standards)
8. [Resolving Conflicts](#resolving-conflicts)

---

## Before You Start

### ✅ Prerequisites

- Microsoft Norway employee or authorized contributor
- GitHub account with access to this repository
- Familiarity with Git and GitHub workflow
- Understanding of your project's purpose and scope

### ✅ Read These First

1. [README.md](README.md) - Overall repository structure and purpose
2. [SECURITY.md](SECURITY.md) - Security requirements and compliance

### Code of Conduct

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information, see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

---

## Getting Started

### Step 1: Set Up Your Local Environment

```bash
# Clone the repository
git clone https://github.com/microsoft-norway/data-analytics-community.git
cd msft-norway-data-analytics-community

# Create a feature branch for your work
git checkout -b projects/[your-name]/[feature-description]

# Example:
git checkout -b projects/jsmith/customer-360-data-lake
```

### Step 2: Understand Your Ownership

**You own**: `projects/[your-name]/` directory
- You have exclusive access to organize your projects
- You are responsible for all content in your folder
- You decide the structure of your sub-projects

**You do NOT own**: Other contributors' folders, templates, best-practices (shared areas)
- Do not modify content outside your folder without explicit permission
- Request write access before making changes to shared resources
- Use Pull Requests for any changes to shared areas

### Step 3: Create Your Project Structure

```bash
# Create your project directory
mkdir -p projects/[your-name]/[project-name]/{architecture,code,deployment,documentation}

# Create a README in your project
touch projects/[your-name]/[project-name]/README.md

# Add your files
# - Add architecture diagrams
# - Add code/templates
# - Add deployment scripts
# - Add documentation
```

## Repository Enforcement Policy

The following rules apply to all contributors and all branches:

1. Create and work from a branch for every change. Do not commit directly on `main`.
2. Keep all contributions aligned with the repository folder structure defined in `README.md` and this guide.
3. Every Pull Request must receive a Copilot agent review automatically when the PR is created.
4. Nobody pushes directly to `main`. Administrators can bypass the review rules only when they merge a pull request.

The `protect-main` ruleset enforces this on `main`:
- Changes arrive through a pull request with one approval from the repository administrators (the code owners in `.github/CODEOWNERS`) and resolved review threads.
- Copilot reviews every pull request, including drafts.
- CodeQL results and secret scanning alerts must be clean before merging.
- Force pushes and deletion of `main` are blocked.

Reference: https://docs.github.com/en/copilot/how-tos/configure-custom-instructions-in-your-ide/add-repository-instructions-in-your-ide

---

## Your Folder Structure

### Example: Complete Project Layout

```
projects/jsmith/
├── README.md (optional - overview of all your projects)
├── customer-360-data-lake/
│   ├── README.md (required - project overview)
│   ├── architecture/
│   │   ├── architecture-diagram.svg
│   │   └── data-flow.md
│   ├── code/
│   │   ├── notebooks/
│   │   ├── scripts/
│   │   └── functions/
│   ├── deployment/
│   │   ├── main.bicep
│   │   ├── parameters.json
│   │   └── deployment-guide.md
│   └── documentation/
│       ├── implementation-guide.md
│       ├── troubleshooting.md
│       └── lessons-learned.md
│
└── fabric-analytics-hub/
    ├── README.md
    ├── architecture/
    ├── code/
    ├── deployment/
    └── documentation/
```

### Rules for Your Folder

✅ **You can freely**:
- Add new subdirectories
- Organize files as needed
- Update all content in your folder
- Delete or rename folders within your space

❌ **You cannot**:
- Modify folders outside `projects/[your-name]/`
- Push directly to `main` (use PR workflow)
- Commit secrets, credentials, or large binaries
- Remove others' content

---

## Content Guidelines

### What to Include

Every project should have:

1. **README.md** (REQUIRED)
   - Project name and description
   - Business problem it solves
   - Key technologies and Azure services
   - Owner name and contact email
   - Getting started instructions
   - Link to detailed documentation

2. **Architecture Documentation**
   - High-level architecture diagram
   - Component descriptions
   - Data flow explanation
   - Security considerations

3. **Deployment Guides**
   - Prerequisites and permissions
   - Step-by-step deployment instructions
   - Parameter configurations
   - Troubleshooting section

4. **Code/Templates**
   - Well-commented code
   - Reusable templates (Bicep, Terraform, ARM)
   - Example notebooks if applicable
   - Error handling and logging

5. **Documentation**
   - Implementation details
   - Configuration options
   - Operational runbooks
   - Lessons learned
   - Known limitations

### What NOT to Include

❌ **Never commit**:
- Passwords, connection strings, API keys
- PII data (customer data, email addresses)
- Real company or customer names in sample data (use fictitious names such as Contoso or Fabrikam)
- Proprietary company secrets
- Files larger than 10MB without prior approval
- .exe, .dll, binary files
- node_modules, venv, __pycache__ (use .gitignore)

---

## Submission Process

### For Projects (Your Folder Only)

```bash
# 1. Create feature branch
git checkout -b projects/[your-name]/[project-name]

# 2. Add your project files
mkdir -p projects/[your-name]/[project-name]/{architecture,code,deployment,documentation}

# 3. Create comprehensive README
# See README template in main README.md

# 4. Commit with proper message, from your GitHub noreply address or another
#    email verified on your GitHub account so the commit links to your profile
git add projects/[your-name]/[project-name]/
git commit -m "project: [your-name]/[project-name] - brief description"

# 5. Push to remote
git push origin projects/[your-name]/[project-name]

# 6. Create Pull Request
# - Title: "Add project: [project-name]"
# - Description: Link to project README
# - Request 1 peer reviewer
```

### For Shared Resources (Templates, Best Practices)

```bash
# 1. Create feature branch
git checkout -b feature/[description]

# 2. Make changes to templates/ or best-practices/
# 3. Update all related documentation

# 4. Commit with message
git commit -m "feature: [templates/best-practices] - description"

# 5. Create Pull Request
# - Title: Clear description of changes
# - Description: Why this change, what it improves
# - Request 2-3 peer reviewers
# - Wait for approval before merging
```

---

## Code Standards

### Python
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use type hints for better maintainability
- Include docstrings for functions and classes
- Add unit tests where applicable

Example:
```python
"""Module description."""

def process_data(input_path: str) -> dict:
    """
    Process data from input path.
    
    Args:
        input_path: Path to input file
        
    Returns:
        Dictionary with processed results
    """
    pass
```

### Azure Bicep / Terraform
- Use consistent naming conventions
- Include parameter descriptions
- Add comments for complex logic
- Document all variables and outputs
- Follow [Azure Naming Conventions](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/naming-and-tagging)

Example:
```bicep
// Main deployment bicep file for Synapse Analytics
param location string = resourceGroup().location
param environment string = 'prod' // 'dev', 'staging', 'prod'
param projectName string

// Create storage account for Synapse
resource storageAccount 'Microsoft.Storage/...' = {
  name: '${projectName}${environment}sa'
  // ...
}
```

### Notebooks (Jupyter, Fabric)
- Include markdown cells explaining each section
- Add comments in code cells
- Document assumptions and data sources
- Include error handling
- Provide sample data or data loading instructions

---

## Documentation Standards

### README.md Template

Every project must include a README with this structure:

```markdown
# [Project Name]

## 📌 Overview
One paragraph describing what this solution does and why it matters.

## 🏗️ Architecture
- High-level architecture diagram
- Key components and their purposes
- Data flow overview

## 🛠️ Technologies & Services
- Azure services used
- Programming languages
- Tools and frameworks

## 📋 Prerequisites
- Required Azure services
- Required permissions
- Software/dependencies

## 🚀 Getting Started
Step-by-step instructions to deploy and run.

## 📊 Example Usage
Include sample code or screenshots.

## 🔒 Security
- Security considerations
- Data classification
- Compliance requirements (if any)

## 📝 Deployment Guide
Link to detailed deployment instructions.

## 👤 Owner
- **Name**: [Your Name]
- **Email**: [Your Email]
- **Team**: [Your Team]
- **Last Updated**: [Date]

## 📚 Related Resources
- Links to related projects
- External documentation
- Learning resources

## ❓ FAQ & Troubleshooting
Common questions and solutions.

## 📄 License
[Include appropriate license if needed]
```

---

## Resolving Conflicts

### Scenario 1: You Need Access to Someone Else's Folder

**Do This**:
1. Create an Issue with `[ACCESS REQUEST]` tag
2. Explain why you need access
3. Get explicit approval from the folder owner
4. Wait for permission grant before proceeding

**Don't**:
- Directly modify their files
- Create a competing folder
- Request repository admin to grant unauthorized access

### Scenario 2: You Find a Bug in Community Code

**Do This**:
1. Create an Issue with `[BUG]` tag
2. Tag the project owner
3. Provide clear reproduction steps
4. Offer to help fix if you have the skills

**Don't**:
- Fix it without consulting the owner
- Work around the bug silently
- Complain without offering solutions

### Scenario 3: You Want to Update Shared Templates

**Do This**:
1. Create a feature branch: `git checkout -b feature/template-update-[description]`
2. Make your changes
3. Update documentation
4. Create PR with detailed explanation
5. Request reviews from template maintainers
6. Merge only after approval

**Don't**:
- Push directly to templates folder
- Make breaking changes without discussion
- Forget to update documentation

### Scenario 4: Accidental Merge / Wrong Commit

**Immediately**:
1. Create an Issue: `[URGENT] Accidental commit - [description]`
2. Tag a repository maintainer
3. Do NOT force push to main

**What Happens**:
- Team will help revert if needed
- Lessons learned discussion
- Process improvement to prevent recurrence

---

## Review Checklist

Before submitting your PR, verify:

### Code Checklist
- [ ] No secrets or credentials committed
- [ ] No large binary files (>10MB)
- [ ] Code follows style guidelines
- [ ] Comments are clear and helpful
- [ ] Error handling is implemented
- [ ] .gitignore is respected

### Documentation Checklist
- [ ] README.md is complete
- [ ] Architecture is documented
- [ ] Deployment steps are clear
- [ ] Examples are provided
- [ ] Owner information is current
- [ ] Links are valid

### Process Checklist
- [ ] Feature branch named properly
- [ ] Commit messages are descriptive
- [ ] Changes only in your folder (if applicable)
- [ ] PR description explains the changes
- [ ] Reviewers have been requested

---

## Questions or Issues?

- **Question about contribution**: Create an Issue with `[QUESTION]` tag
- **Need help with Git workflow**: Message repository maintainers
- **Found a security issue**: See [SECURITY.md](SECURITY.md)
- **Want to suggest repository improvements**: Create an Issue with `[FEEDBACK]` tag

---

**Happy contributing! 🎉**

Last Updated: April 2026
