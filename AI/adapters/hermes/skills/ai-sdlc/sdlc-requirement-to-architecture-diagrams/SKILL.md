---
name: sdlc-requirement-to-architecture-diagrams
description: Generate C4, ER, and sequence diagrams from requirements.
version: 1.0.0
author: PandulaGo, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [SDLC, Architecture, Diagrams, Mermaid]
    category: software-development
    requires_toolsets: [terminal, file, web]
---

# SDLC Requirement-to-Architecture-Diagrams Skill

Generate high-level architecture diagrams from finalized requirements. Produces C4 Level 1 (System Context), C4 Level 2 (Container), ER (Entity-Relationship), and 1-2 key sequence diagrams in Mermaid format. Renders all diagrams to PNG using mmdc.

## When to Use

- After requirements (FR-*, NFR-*) are finalized in `analysis.md` Section 2
- When you need visual architecture documentation before detailed design
- When starting a new project and need to understand system boundaries
- User says things like "generate architecture diagrams", "create C4 diagrams", "draw the system"

Don't use for:
- Starting a new project (use `/sdlc-start` instead)
- Checking pipeline status (use `/sdlc-status` instead)
- Research without diagramming (use `/sdlc-research` instead)

## Prerequisites

- An SDLC project must exist with finalized requirements in `Docs/ai-sdlc/<slug>/analysis.md` Section 2
- Mermaid CLI (`mmdc`) installed and working: `mmdc -i file.mmd -o file.png`
- Write access to `Docs/diagrams/` folder
- Read access to `AI/standards/` folder

## Quick Reference

| Usage | Description |
|-------|-------------|
| `/sdlc-requirement-to-architecture-diagrams` | Generate all diagrams from requirements |
| `/sdlc-requirement-to-architecture-diagrams <slug>` | Generate for a specific project |

## Procedure

### 1. Read Requirements

Read `Docs/ai-sdlc/<slug>/analysis.md` Section 2 (Requirements). Extract:
- All FR-* (Functional Requirements)
- All NFR-* (Non-Functional Requirements)
- User Stories
- Acceptance Criteria
- Data & Storage needs from `idea.md` (if available)

If requirements are not finalized or Section 2 is empty, STOP and tell the user to complete requirements first.

### 2. Ask Clarifying Questions (Max 5)

Ask up to 5 clarifying questions before drawing. Focus on:
1. **Technology choices**: Any specific frameworks, databases, or cloud providers?
2. **Deployment**: Cloud, on-premise, hybrid, containerized?
3. **Integrations**: Third-party APIs, auth providers, payment processors?
4. **Scale**: Expected users, requests/sec, data volume?
5. **Security**: Auth method, compliance needs (GDPR, HIPAA, etc.)?

If the requirements already answer these, skip the question. Never ask more than 5.

### 3. List Building Blocks

Before drawing, explicitly list:
- **Actors**: Who interacts with the system
- **External Systems**: Third-party services, APIs, databases outside our control
- **Core Components**: Major internal components/services
- **Data Stores**: Databases, caches, file storage, queues
- **Integrations**: How components connect (REST, gRPC, message queue, etc.)

### 4. Write C4 Level 1 (System Context) Diagram

Create `Docs/diagrams/c4-context.mmd`:

```mermaid
C4Context
    title System Context Diagram — <Project Name>

    Person(user, "User", "Description")
    System(system, "System Name", "Description")
    System_Ext(external, "External System", "Description")

    Rel(user, system, "Uses", "HTTPS")
    Rel(system, external, "Calls", "REST API")
```

Rules:
- Maximum 10 boxes (Person + System + System_Ext combined)
- Every arrow (Rel) must be labeled with the interaction type
- Include technology/protocol on arrows where known
- Do NOT include internal components

### 5. Write C4 Level 2 (Container) Diagram

Create `Docs/diagrams/c4-container.mmd`:

```mermaid
C4Container
    title Container Diagram — <Project Name>

    Person(user, "User", "Description")
    Container(web, "Web App", "React", "Description")
    Container(api, "API", "Node.js/Express", "Description")
    ContainerDb(db, "Database", "PostgreSQL", "Description")

    Rel(user, web, "Uses", "HTTPS")
    Rel(web, api, "Calls", "REST/JSON")
    Rel(api, db, "Reads/Writes", "SQL")
```

Rules:
- Maximum 10 boxes (Person + Container + ContainerDb + ContainerQueue combined)
- Every arrow (Rel) must be labeled
- Include technology on each container
- Show all major containers

### 6. Write ER Diagram

Create `Docs/diagrams/er-diagram.mmd`:

```mermaid
erDiagram
    USER {
        uuid id PK
        string email
        string name
        datetime created_at
    }
    ORDER {
        uuid id PK
        uuid user_id FK
        decimal total
        datetime created_at
    }
    USER ||--o{ ORDER : "places"
```

Rules:
- Derive entities and relationships from the Data Model in requirements
- Include primary keys (PK), foreign keys (FK), and key attributes
- Show cardinality on all relationships
- Only include entities mentioned in or implied by requirements

### 7. Write Sequence Diagram(s)

Create `Docs/diagrams/sequence-<flow-name>.mmd` for 1-2 key flows:

```mermaid
sequenceDiagram
    actor User
    participant Web as Web App
    participant API as API Server
    participant DB as Database

    User->>Web: Submit login form
    Web->>API: POST /api/auth/login
    API->>DB: Query user by email
    DB-->>API: User record
    API-->>Web: JWT token
    Web-->>User: Redirect to dashboard
```

Rules:
- Identify key flows from User Stories / Acceptance Criteria
- Use `->>` for requests, `-->>` for responses
- Label all messages
- Include 1-2 most important flows

### 8. Render Diagrams

Run `mmdc` for each `.mmd` file:
```
mmdc -i Docs/diagrams/c4-context.mmd -o Docs/diagrams/c4-context.png
mmdc -i Docs/diagrams/c4-container.mmd -o Docs/diagrams/c4-container.png
mmdc -i Docs/diagrams/er-diagram.mmd -o Docs/diagrams/er-diagram.png
mmdc -i Docs/diagrams/sequence-<flow>.mmd -o Docs/diagrams/sequence-<flow>.png
```

If `mmdc` is not available, skip rendering and note that PNGs need to be generated manually.

### 9. Update analysis.md

Append to Section 3 (Design) of `Docs/ai-sdlc/<slug>/analysis.md`:

```markdown
### Architecture Diagrams

| Diagram | Source | Rendered |
|---------|--------|----------|
| System Context (C4 L1) | `Docs/diagrams/c4-context.mmd` | `Docs/diagrams/c4-context.png` |
| Container (C4 L2) | `Docs/diagrams/c4-container.mmd` | `Docs/diagrams/c4-container.png` |
| ER Diagram | `Docs/diagrams/er-diagram.mmd` | `Docs/diagrams/er-diagram.png` |
| Sequence: <flow> | `Docs/diagrams/sequence-<flow>.mmd` | `Docs/diagrams/sequence-<flow>.png` |

### Assumptions
- Assumption: [list each assumption explicitly]

### Open Risks
- [list each open risk]
```

### 10. Offer Follow-ups

After completing the diagrams, offer:
- Component diagram (C4 Level 3) for internal component breakdown
- Additional sequence diagrams for other key flows
- Updated ER diagram if data model changes

## Pitfalls

- **Inventing requirements**: Only diagram what's in the requirements. Never add components not mentioned.
- **Too many boxes**: C4 diagrams must have ≤10 boxes. If more are needed, group them.
- **Unlabeled arrows**: Every arrow must be labeled. Unlabeled arrows fail the quality gate.
- **mmdc not available**: Save .mmd files and note PNGs need manual rendering.
- **Missing requirements**: If Section 2 of analysis.md is empty or incomplete, STOP and tell the user.
- **Overwriting diagrams**: If diagrams already exist, ask before overwriting.

## Verification

- All 4 diagram sets created (.mmd + .png)
- Diagrams render without errors
- C4 diagrams have ≤10 boxes each
- All arrows are labeled
- ER diagram matches Data Model in requirements
- Sequence diagrams match User Stories / Acceptance Criteria
- Assumptions are explicitly marked
- Open risks are listed
- Diagram references added to analysis.md Section 3
- No requirements were invented
