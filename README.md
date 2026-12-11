# Microsoft Norway Data & Analytics Community

**A collaborative repository for Data and Analytics Solution Engineers and Cloud Solution Architects in Microsoft Norway**

---

## 📌 Purpose

This repository serves as a centralized hub for Microsoft Norway's Data and Analytics Solution Engineers and Cloud Solution Architects to:

- **Share** reusable projects, demos, and solutions with clearly stated readiness and limitations
- **Collaborate** on data and analytics initiatives across customers and engagements
- **Reuse** proven architectural patterns, templates, and best practices
- **Document** learnings from field implementations across Microsoft Fabric, Azure Data Platform, and AI workloads
- **Build** community knowledge and accelerate time-to-value for customers

---

## 👥 Target Audience

- Data and Analytics Solution Engineers
- Cloud Solution Architects (Data & Analytics focus)
- Customer Engineering teams working on data and analytics projects

---

## Demo catalogue

**Project owner and repository maintainer: Hanif Tadjik (Hanifff), haniftadjik@microsoft.com.**

These six examples use synthetic data and are **demonstrations, not production-ready or
supported Microsoft products**. Start with each project's README for architecture,
permissions, setup, deployment, costs, cleanup and known limitations.

| Demo | Workload and example | Setup and details | Original source |
| --- | --- | --- | --- |
| Fabric IQ operations | Planning, maintenance and procurement models, data agents, streaming telemetry and an Operations Hub Fabric App | [Project README](projects/haniftadjik/fabric-iq-samples/README.md) | [Public repo](https://github.com/Hanifff/fabric-iq-samples) |
| Agentic SAP ingestion | Copilot and Fabric MCP building metadata-driven ingestion pipelines with synthetic SAP extracts | [Project README](projects/haniftadjik/fabric-agentic-sap-ingestion/README.md) | [Public repo](https://github.com/Hanifff/fabric-agentic-sap-ingestion) |
| AI features in Azure databases | Cosmos DB hybrid/vector search, PostgreSQL AI and graph queries, with a runnable demo app | [Project README](projects/haniftadjik/ai-features-in-azure-databases/README.md) | [Public repo](https://github.com/Hanifff/ai-features-in-azure-databases) |
| Azure SQL authorization | Entra-group-driven row-level access, SQL tests and optional REST/GraphQL APIs with API Management | [Project README](projects/haniftadjik/azure-sql-rls-entra-groups/README.md) | [Public repo](https://github.com/Hanifff/azure-sql-rls-entra-groups) |
| Fabric IQ Customer 360 | Compare data-agent reasoning with and without ontology on the same fictional customer data | [Project README](projects/haniftadjik/fabric-iq-c360/README.md) | [Public repo](https://github.com/Hanifff/fabric-iq-c360) |
| Databricks Unity Catalog to Fabric | Governed data sharing, private-network prerequisites, sample data and deployment helpers | [Project README](projects/haniftadjik/databricks-uc-to-fabric/README.md) | [Public repo](https://github.com/Hanifff/databricks-uc-to-fabric) |

Each project keeps its runnable tree under `code/`. Run commands from the documented
project directory; do not run all demos from the repository root. Deployment scripts
can create billable resources or replace sample data. Review their scope first.
Technical READMEs and required setup guides are included; blogs, presentations and
personal delivery documents are not.

Source provenance and license notices are retained per project. The repository's MIT
license does not replace the BSD or other license notices within imported samples.

---

## 📂 Repository Structure

To maintain organization and prevent conflicts as this repository grows, please follow this strict directory structure:

```
msft-norway-data-analytics-community/
│
├── README.md (this file)
├── SECURITY.md
├── CONTRIBUTING.md
│
├── projects/
│   ├── [project-owner]/
│   │   ├── [project-name]/
│   │   │   ├── README.md (project overview)
│   │   │   ├── architecture/
│   │   │   ├── code/
│   │   │   ├── deployment/
│   │   │   ├── documentation/
│   │   │   └── assets/
│   │
│   └── [project-owner]/
│       └── [another-project]/
│
├── templates/
│   ├── azure-data-platform/
│   ├── fabric-solutions/
│   ├── ai-workloads/
│   └── terraform-bicep/
│
├── best-practices/
│   ├── architecture/
│   ├── deployment/
│   ├── security/
│   └── performance/
│
└── shared-resources/
    ├── reusable-code/
    ├── utilities/
    └── documentation/
```

---

## 🚀 Quick Start

### 1. **Adding Your Project**

Create your project following this structure:

```bash
projects/[your-name]/[project-name]/
├── README.md
├── architecture/
│   └── architecture-diagram.md or .svg
├── code/
│   └── [implementation files]
├── deployment/
│   └── [Bicep, Terraform, ARM templates]
└── documentation/
    └── [detailed guides, decisions, learnings]
```

### 2. **Project README Template**

Every project folder **MUST** include a README.md with:

```markdown
# [Project Name]

## Overview
Brief description of what this solution does.

## Architecture
High-level architecture overview and diagram.

## Prerequisites
- Required services
- Required permissions
- Software/tools needed

## Getting Started
Step-by-step instructions to deploy or run.

## Owner
- Name: [Your Name]
- Email: [Your Email]
- Last Updated: [Date]

## Components
- List key components
- Technologies used
- Azure services involved

## Deployment
Instructions on how to deploy this solution.

## Contributing
Link back to CONTRIBUTING.md for collaboration guidelines.
```

---

## 📋 Collaboration Guidelines

### Repository Enforcement (Required)

- Branch-first workflow is mandatory for all contributors.
- Follow the repository folder structure in this README and `CONTRIBUTING.md`.
- Every PR must include an automatic Copilot agent review.
- Nobody pushes directly to `main`. Administrators can bypass the review rules only
  when they merge a pull request.

Detailed policy and instructions:
- `CONTRIBUTING.md`
- `.github/copilot-instructions.md`

### **Ownership & Responsibility**

✅ **DO:**
- Own your project folder: `projects/[your-name]/`
- Update your project README with contact information
- Clearly document your project structure and purpose
- Respond to questions or requests related to your projects

❌ **DON'T:**
- Modify another team member's project without explicit permission
- Delete or rename directories that don't belong to you
- Leave projects undocumented or with unclear ownership
- Commit large binaries (>10MB) without discussion

### **Branch Strategy**

```
main - reviewed content with explicit demo/production-readiness labels
├── Pull Request Reviews Required
└── All changes must include updated documentation

develop - stable development branch
└── Feature branches merge here before main
```

`develop` is not currently provisioned. Until it exists, open feature-branch pull
requests against `main`. The `protect-main` ruleset on `main` requires a pull request
with one approval from the repository administrators (the code owners in
`.github/CODEOWNERS`), resolved review threads, a Copilot review, clean CodeQL results
and resolved secret scanning alerts. It also blocks force pushes and deletion.

### **Commit Message Convention**

Use clear, descriptive commit messages:

```
project: [owner]/[project-name] - brief description

Example:
project: jsmith/customer-data-lake - added Synapse pipeline templates
feature: best-practices/security - updated latest authentication patterns
chore: templates/fabric - reorganized folder structure
docs: shared-resources - updated deployment guide
```

### **Pull Request Process**

1. **Create a feature branch** from `develop`:
   ```bash
   git checkout -b projects/[your-name]/[feature-description]
   ```

2. **Make your changes** in your designated folder

3. **Submit a Pull Request** with:
   - Clear description of changes
   - Link to related documentation
   - Testing/validation results (if applicable)

4. **Request review** from at least one peer

5. **Address feedback** and merge after approval

---

## 🏗️ Directory Conventions

### **Projects Folder**
- **Owner-based structure**: `projects/[your-name]/`
- Each engineer owns their folder exclusively
- Sub-organize by project: `projects/[your-name]/[project-name]/`
- **No nested changes outside your folder without permission**

### **Templates Folder**
- Shared, reusable solution templates
- Organized by platform (Fabric, Azure Data Platform, AI)
- Well-documented with usage examples
- Community-maintained (review and approval required for changes)

### **Best Practices Folder**
- Architecture patterns and lessons learned
- Deployment strategies
- Security recommendations
- Performance optimization guides

### **Shared Resources Folder**
- Utility scripts and tools
- Reusable code snippets
- Common documentation
- Shared by all team members

---

## ✅ Approval & Governance

### **New Project Submission**
1. Create folder under `projects/[your-name]/[project-name]/`
2. Include complete README.md
3. Submit PR with clear description
4. Receive approval from 1 peer reviewer
5. Merge to `develop` → eventually to `main`

### **Updates to Templates/Best Practices**
- Requires review from 2+ team members
- Ensure backward compatibility
- Update all related documentation
- Add version notes if applicable

### **Archive Old Projects**
- Projects inactive for 12+ months should be archived
- Move to `/archive/` folder
- Keep as reference but mark as deprecated
- Update README to reflect deprecated status

---

## 🔒 Security & Standards

- **No secrets in code**: Use Azure Key Vault references, not hardcoded credentials
- **No PII data**: Anonymize customer data in examples
- **License compliance**: Ensure all code/templates comply with Microsoft standards
- **IP sensitivity**: Mark proprietary or customer-specific content clearly
- Review [SECURITY.md](SECURITY.md) for detailed security guidelines

---

## 📝 Contributing

**Before contributing**, please:

1. Read this README completely
2. Understand your folder structure responsibilities
3. Review already published projects for patterns
4. Follow the commit message convention
5. Include comprehensive documentation
6. Test your contributions locally

---

## 🤝 Communication & Feedback

- **Questions?** Open an issue with the **Question** form (`[QUESTION]` tag)
- **Found a bug?** Open an issue with the **Bug** form (`[BUG]` tag)
- **Have feedback?** Open an issue with the **Feedback** form (`[FEEDBACK]` tag)
- **Found a security vulnerability?** Do not open an issue; follow [SECURITY.md](SECURITY.md)
- **Want to collaborate?** Reach out to the project owner directly

---

## 📞 Repository Maintainers

- **Sole project maintainer**: Hanif Tadjik ([Hanifff](https://github.com/Hanifff)) — haniftadjik@microsoft.com
- Microsoft organization administrators and required service accounts retain their
  organization-level authority; this designation does not change those permissions.

---

## 📊 Repository Statistics

Monitor repository health:
- Total Projects: [Auto-tracked]
- Active Contributors: [Auto-tracked]
- Last Updated: [Auto-tracked]

---

## 📚 Additional Resources

- [Microsoft Fabric Documentation](https://learn.microsoft.com/en-us/fabric/)
- [Azure Data Platform Best Practices](https://learn.microsoft.com/en-us/azure/architecture/data-guide/)
- [Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/)
- [AI Architecture Guide](https://learn.microsoft.com/en-us/azure/architecture/ai/)

---

## Code of Conduct

This project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
For more information, see the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com) with any additional questions or comments.

---

**Last Updated**: December 2026  
**Version**: 1.0
