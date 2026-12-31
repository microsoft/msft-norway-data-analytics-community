# Microsoft Norway Data & Analytics Community

**A collaborative repository for Data and Analytics Solution Engineers and Cloud Solution Architects in Microsoft Norway**

Anyone can browse, run and reuse the demos, and report problems. Only Microsoft employees
can add projects, and pull requests from others aren't accepted.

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

**Browse the demos at <https://microsoft.github.io/msft-norway-data-analytics-community/>.**
Each demo page says what the demo shows, what you need and what it costs, and gives a
quick start. You can open the demo in GitHub Codespaces with its tools installed, or
download only its files. The site and the table below are generated from each
project's folder and `demo.json`, so new projects appear once their pull request is merged.

**Project owner and repository maintainer: Hanif Tadjik (Hanifff), haniftadjik@microsoft.com.**

These examples use synthetic data and are **demonstrations, not production-ready or
supported Microsoft products**. Start with each project's README for architecture,
permissions, setup, deployment, costs, cleanup and known limitations.

<!-- catalogue:start -->
| Demo | What it shows | Products | Get started |
| --- | --- | --- | --- |
| [Agentic SAP ingestion](https://microsoft.github.io/msft-norway-data-analytics-community/fabric-agentic-sap-ingestion/) | GitHub Copilot and the Fabric MCP server build metadata-driven ingestion pipelines that load synthetic SAP extracts into a bronze lakehouse. | Microsoft Fabric, Fabric Data Factory, GitHub Copilot | [Guide](projects/haniftadjik/fabric-agentic-sap-ingestion/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Ffabric-agentic-sap-ingestion%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/fabric-agentic-sap-ingestion) |
| [AI features in Azure databases](https://microsoft.github.io/msft-norway-data-analytics-community/ai-features-in-azure-databases/) | Keyword, vector, hybrid and graph retrieval over the same synthetic tickets in Cosmos DB and PostgreSQL, with a Flask app that shows how retrieval changes grounded answers. | Azure Cosmos DB, Azure Database for PostgreSQL, Microsoft Foundry | [Guide](projects/haniftadjik/ai-features-in-azure-databases/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Fai-features-in-azure-databases%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/ai-features-in-azure-databases) |
| [Azure SQL authorization](https://microsoft.github.io/msft-norway-data-analytics-community/azure-sql-rls-entra-groups/) | Database-enforced read and write access driven by Microsoft Entra groups, with SQL tests and optional REST and GraphQL APIs behind API Management. | Azure SQL, Microsoft Entra ID, Azure Functions, Azure API Management | [Guide](projects/haniftadjik/azure-sql-rls-entra-groups/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Fazure-sql-rls-entra-groups%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/azure-sql-rls-entra-groups) |
| [Databricks Unity Catalog to Fabric](https://microsoft.github.io/msft-norway-data-analytics-community/databricks-uc-to-fabric/) | Govern synthetic tables with Unity Catalog policies in Azure Databricks, then share them with Fabric through a mirrored catalog and OneLake roles. | Azure Databricks, Microsoft Fabric, OneLake | [Guide](projects/haniftadjik/databricks-uc-to-fabric/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Fdatabricks-uc-to-fabric%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/databricks-uc-to-fabric) |
| [Fabric IQ Customer 360](https://microsoft.github.io/msft-norway-data-analytics-community/fabric-iq-c360/) | Two data agents answer the same questions over the same fictional customer data, one with an ontology and one without, so you can compare their grounding. | Microsoft Fabric, Fabric IQ, Power BI | [Guide](projects/haniftadjik/fabric-iq-c360/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Ffabric-iq-c360%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/fabric-iq-c360) |
| [Fabric IQ operations](https://microsoft.github.io/msft-norway-data-analytics-community/fabric-iq-samples/) | Planning, maintenance and procurement models, data agents, streaming telemetry and an Operations Hub Fabric App over synthetic Contoso operations data. | Microsoft Fabric, Fabric IQ, Real-Time Intelligence, Power BI | [Guide](projects/haniftadjik/fabric-iq-samples/README.md) · [Open in Codespaces](https://codespaces.new/microsoft/msft-norway-data-analytics-community?quickstart=1&devcontainer_path=.devcontainer%2Ffabric-iq-samples%2Fdevcontainer.json) · [Source repo](https://github.com/Hanifff/fabric-iq-samples) |
<!-- catalogue:end -->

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
├── catalog/ (builds the demo catalogue site; see CONTRIBUTING.md)
├── .devcontainer/ (Codespaces: a shared Dockerfile and a generated configuration per demo)
│
├── projects/
│   ├── [contributor]/
│   │   ├── [project-name]/
│   │   │   ├── README.md (project overview)
│   │   │   ├── demo.json (catalogue entry and Codespaces setup)
│   │   │   ├── architecture/
│   │   │   ├── code/
│   │   │   ├── deployment/
│   │   │   ├── documentation/
│   │   │   └── assets/
│   │
│   └── [contributor]/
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

## 🤝 Communication & Feedback

- **Questions?** Open an issue with the **Question** form (`[QUESTION]` tag)
- **Found a bug?** Open an issue with the **Bug** form (`[BUG]` tag)
- **Have feedback?** Open an issue with the **Feedback** form (`[FEEDBACK]` tag)
- **Found a security vulnerability?** Do not open an issue; follow [SECURITY.md](SECURITY.md)
- **Microsoft employee with a demo to share?** See [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📞 Repository Maintainers

- **Repository owner and maintainer**: Hanif Tadjik ([Hanifff](https://github.com/Hanifff)) — haniftadjik@microsoft.com
- Contributors are credited as the authors of their demos.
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
