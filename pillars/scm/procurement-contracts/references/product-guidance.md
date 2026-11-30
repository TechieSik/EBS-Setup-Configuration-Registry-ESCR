# EBS Procurement Contracts Product Guidance

Use these public Oracle article URLs for the Procurement Contracts (pc) pillar. The structure adapts FSCR's offering-level reference pattern to EBS. Only links and original applicability notes are stored here.

Verified on **30 November 2026** by opening authoritative Oracle pages and checking titles and task-relevant sections. These are Release 12.2 references, not proof of a target patch level. This is the reference-check date, not Oracle's publication date. No live EBS calls were made.

## Source precedence

- Use the approved **V4 workbook** for operational task sequence, desired values and reviewed routes. Use **BR100** for design/source context; reconcile differences explicitly.
- Apply the current task procedure and interface support qualification. An article or API-available flag neither implements a writer nor approves an action.
- Keep customer values, workbooks, environment identities and observed evidence in the private project. No client-specific values or installed manual copies are included here.

## Coverage by task family

All 24 current catalog task IDs are indexed below. Relevant product guidance does not imply complete field validation, live setup proof or executable support.

| Task family | Catalog tasks | Reference IDs | Coverage boundary |
| --- | --- | --- | --- |
| Implementation and scope | Context only | PC-GUIDE, PC-IMPLEMENTATION, DOC-LIBRARY | Dependencies and planning context; V4 governs operational sequence. |
| Access, profiles and OU Contract Terms | OKC01, OKC05, OKC14, OKC32 | PC-SETUP, PC-REPOSITORY, EBS-PROFILES | Functional context; complete responsibility/exclusion and effective-access evidence remains necessary. |
| Document numbering | OKC02, OKC03, OKC04 | EBS-SEQUENCES, PC-SETUP | Definitions, categories and assignments; no automatic writer qualification. |
| Terms Library content, numbering and output | OKC15, OKC16, OKC17, OKC20, OKC36, OKC38 | PC-SETUP, PC-LIBRARY, PC-PROGRAMS | Content, schemes, layouts and import guidance; approval, version and field coverage remain explicit. |
| Repository types, roles, DFF and CRM access | OKC21, OKC39, OKC40, OKC41, OKC51 | PC-REPOSITORY, API-RESOURCES | Repository context; exact membership/roles and DFF segment fields need qualified procedures. |
| Repository AME | OKC22, OKC23, OKC24, OKC43 | PC-REPOSITORY, AME-IMPLEMENTATION, AME-ATTRIBUTES, AME-CONDITIONS, AME-GROUPS, AME-RULES | Policy, attributes, conditions, groups, rules and tests; no blanket API certification. |
| Request access and concurrent processing | OKC25, OKC46 | PC-PROGRAMS, EBS-REQUEST-GROUPS, API-CONCURRENT | Program identity, request access and documented interfaces; execution and business state need separate proof. |
| Runtime transactions | Context only | PC-LIFECYCLE, PC-REPOSITORY | Acceptance-test context; no transaction adapter or new catalog task. |
| Supported write-interface qualification | Context only | API-CONCURRENT, API-RESOURCES, API-REPOSITORY | Operation-level documentation differs from qualified full routes and authorized execution. |

## Distinguish the work

**Library setup** establishes reusable sections, clauses, templates and organizational policies. Library approval/version controls differ from approval of a purchasing or sourcing business document. Document sequence definitions, categories and assignments differ from section-and-clause display numbering schemes.

**Repository setup** establishes standalone Repository contract types, contact roles, access, DFF context and approval integration. CRM resource groups and AME approver groups are different objects; verify their target identity and membership semantics.

**Runtime transactions** use definitions to author, negotiate, approve, sign and administer particular contracts or business documents. These are acceptance-test scenarios; an article does not add or authorize a registry transaction adapter.

**Supported write interfaces** need operation-level evidence. The concurrent-processing and Resource Manager references document particular APIs. They do not certify every package named in a workbook or every step of a task. Inspect installed scope/signatures, privileges, reviewed inputs, error/commit behavior and postconditions before enabling any future writer. A successful return or request ID alone does not prove business completion.

Library/workflow approvals, Repository AME business approvals and registry execution approvals remain distinct.

## Use first

### DOC-LIBRARY: EBS Release 12.2 documentation library

- URL: [EBS Release 12.2 documentation library](https://docs.oracle.com/cd/E79783_03/current/html/doclist.html)
- Type: oracle documentation
- Category: release selection
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Locate product guides and compare editions with the verified target.
- Do not use for: Treating the current library path as the target patch level.
- Coverage limit: Guide discovery only.

### PC-GUIDE: Procurement Contracts Implementation and Administration Guide

- URL: [Procurement Contracts Implementation and Administration Guide](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/)
- Type: oracle documentation
- Category: Procurement Contracts
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Start PC scope and navigate implementation and library chapters.
- Do not use for: Fusion Enterprise Contracts or a complete executable setup specification.
- Coverage limit: Includes functions outside the current task catalog.

### PC-IMPLEMENTATION: Implementation Overview

- URL: [Implementation Overview](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392338.htm)
- Type: oracle documentation
- Category: PC implementation
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Check product dependencies and implementation planning.
- Do not use for: Replacing the V4 operational sequence with the guide sequence.
- Coverage limit: Dependency reference; V4 remains operational sequence authority.

## Additional references

### PC-SETUP: Setting Up Oracle Procurement Contracts

- URL: [Setting Up Oracle Procurement Contracts](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392339.htm)
- Type: oracle documentation
- Category: Contract Terms setup
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review organizations, Contract Terms policies, profiles, security, layouts, numbering schemes and external import.
- Do not use for: Assuming library approvers equal business-document approvers or certifying workbook PL/SQL calls.
- Coverage limit: Functional context; full responsibility/exclusion administration needs additional qualified procedure evidence.

### PC-LIBRARY: Setting Up Contract Terms Library

- URL: [Setting Up Contract Terms Library](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T393963.htm)
- Type: oracle documentation
- Category: Terms Library
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Plan reusable sections, clauses, templates, imports, approval and validation.
- Do not use for: Treating draft content, submitted imports or previews as approved library content.
- Coverage limit: Exact API signatures and writer support are not established by functional guidance.

### PC-REPOSITORY: Setting Up Contract Repository

- URL: [Setting Up Contract Repository](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T419222.htm)
- Type: oracle documentation
- Category: Contract Repository
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review Repository types, contact roles, AME integration, DFF use and resource-dependent access.
- Do not use for: Confusing Repository contracts with library templates or CRM groups with AME groups.
- Coverage limit: Documents employee-resource prerequisites; not every group/member API or full DFF segment procedure.

### PC-LIFECYCLE: Introduction to Oracle Procurement Contracts

- URL: [Introduction to Oracle Procurement Contracts](https://docs.oracle.com/cd/E26401_01/doc.122/e48946/T392333T392336.htm)
- Type: oracle documentation
- Category: PC runtime
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Design acceptance scenarios using approved terms on purchasing or sourcing documents.
- Do not use for: Treating transaction authoring, signature or fulfillment as implemented registry configuration.
- Coverage limit: Runtime context only; adds no transaction adapter or task.

### EBS-SEQUENCES: Defining Document Sequences

- URL: [Defining Document Sequences](https://docs.oracle.com/cd/E26401_01/doc.122/e22953/T174296T174308.htm)
- Type: oracle documentation
- Category: document numbering
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Distinguish sequence definitions, categories, assignments, ownership and effective dates.
- Do not use for: Equating document sequences with section/clause numbering or certifying internal packages.
- Coverage limit: Target identities and any programmatic route need separate qualification.

### AME-IMPLEMENTATION: Implementing Oracle Approvals Management

- URL: [Implementing Oracle Approvals Management](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405160.htm)
- Type: oracle documentation
- Category: Repository AME
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Document approval business cases and representative transaction-type tests.
- Do not use for: Copying another application's transaction type or approval policy into Repository.
- Coverage limit: Pair generic AME methodology with Repository integration and target evidence.

### AME-ATTRIBUTES: Attributes

- URL: [Attributes](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405161.htm)
- Type: oracle documentation
- Category: Repository AME attributes
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review attribute names, static/dynamic usage and transaction-type applicability.
- Do not use for: Assuming every transaction type uses an attribute or enabling unreviewed dynamic SQL.
- Coverage limit: Functional administration guidance does not certify attribute-writing APIs.

### AME-CONDITIONS: Conditions

- URL: [Conditions](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405162.htm)
- Type: oracle documentation
- Category: Repository AME conditions
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review condition types, ranges, scope and transaction-type availability.
- Do not use for: Treating an API-available workbook flag as supported condition-writing proof.
- Coverage limit: Follow the reviewed V4 route and support qualification; no writer is enabled here.

### AME-GROUPS: Approver Groups

- URL: [Approver Groups](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405164.htm)
- Type: oracle documentation
- Category: Repository AME groups
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review approver ordering, nesting and static/dynamic membership.
- Do not use for: Treating AME approver groups and CRM resource groups as identical objects.
- Coverage limit: Functional behavior does not certify every group-writing interface.

### AME-RULES: Rules

- URL: [Rules](https://docs.oracle.com/cd/E26401_01/doc.122/e59054/T405156T405165.htm)
- Type: oracle documentation
- Category: Repository AME routing
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Assemble approval rules after required conditions, approvals and groups exist.
- Do not use for: Copying rule IDs or treating rule creation as an approval test.
- Coverage limit: Rule use and expected approval lists need transaction-type-specific evidence.

### PC-PROGRAMS: Concurrent Programs

- URL: [Concurrent Programs](https://docs.oracle.com/cd/E26401_01/doc.122/e48929/T256665T256676.htm)
- Type: oracle documentation
- Category: Contracts programs
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Identify Contracts import, index and Repository programs and restart behavior.
- Do not use for: Assuming every program applies to Buy contracts or reading authorizes submission.
- Coverage limit: Imports, maintenance, status changes and purges have different effects; review the exact request.

### EBS-REQUEST-GROUPS: Concurrent Processing: request groups

- URL: [Concurrent Processing: request groups](https://docs.oracle.com/cd/E26401_01/doc.122/e22953/T174296T575591.htm)
- Type: oracle documentation
- Category: request access
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review programs available to the Contracts responsibility through its request group.
- Do not use for: Confusing request groups with request sets or membership with successful execution.
- Coverage limit: Request authorization and actual request execution require separate evidence.

### EBS-PROFILES: User Profiles

- URL: [User Profiles](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T457084.htm)
- Type: oracle documentation
- Category: profile interpretation
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Interpret profile levels and hierarchy before assessing Contracts behavior.
- Do not use for: Treating raw SITE assignments as effective values or certifying FND_PROFILE.SAVE.
- Coverage limit: Check each option's supported levels and the target user/responsibility context.

### API-CONCURRENT: PL/SQL APIs for Concurrent Processing

- URL: [PL/SQL APIs for Concurrent Processing](https://docs.oracle.com/cd/E26401_01/doc.122/e22961/T302934T458258.htm)
- Type: oracle documentation
- Category: documented concurrent interfaces
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Review documented FND_PROGRAM and FND_REQUEST operations for future exact adapters.
- Do not use for: Claiming documented APIs are implemented/authorized or request IDs prove business success.
- Coverage limit: Verify installed signatures, privileges, payload, error/commit behavior and postconditions.

### API-RESOURCES: Resource Manager Public APIs

- URL: [Resource Manager Public APIs](https://docs.oracle.com/cd/E26401_01/doc.122/e48943/T358453T120189.htm)
- Type: oracle documentation
- Category: documented CRM interfaces
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Compare documented CREATE_RESOURCE and CREATE_RESOURCE_GROUP with the exact requirement.
- Do not use for: Extending that support to every role, usage, membership or internal routine.
- Coverage limit: Documents certain public APIs, not certification of the complete CRM setup route.

### API-REPOSITORY: Oracle Integration Repository

- URL: [Oracle Integration Repository](https://docs.oracle.com/cd/E26401_01/doc.122/e20923/T291171T329891.htm)
- Type: oracle documentation
- Category: interface qualification
- Relevance: high
- Authority: product documentation
- Freshness: version-sensitive
- Use when: Inspect installed public/internal/private interface scope and details before qualifying writers.
- Do not use for: Treating package names, eTRM listings or internal interfaces as sufficient automation support.
- Coverage limit: Discovery differs from implemented adapters, grants, exact action approval and business validation.

## Structured index and FSCR design source

The adjacent [article index](article-index.json) records stable reference IDs, task mappings, verification scope and upstream design-file hashes. Its reference objects follow FSCR's metadata vocabulary; the extended index is an EBS artifact, not a claim that the unmodified Fusion schema validates the whole file.

Design inspected: the Enterprise Contracts reference page, product-guidance reference-entry schema, and Procurement offering/routing sections listed in the index. No Fusion task codes, roles, REST routes or business-object metadata are adopted.
