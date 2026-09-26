# Software Requirements Specification (SRS)

## AI-Driven 3D Dental Restoration and Denture Reconstruction System

**Document ID:** SRS-AIDR-001
**Version:** 1.0
**Status:** System Requirements Baseline
**Date:** 24 September 2026
**Intended deployment:** Clinical/laboratory decision-support and digital dental design workflow
**Primary output:** Clinically reviewable, CAD/CAM-ready 3D restoration model

> **Regulatory note:** This SRS sets out engineering requirements only — it does not determine the system's regulatory classification. A system that reconstructs or designs dental prostheses for clinical use may fall under medical-device regulation, depending on its intended use, the claims made about it, the jurisdiction, and the surrounding workflow. The FDA currently recognises 510(k), De Novo, and PMA as possible premarket routes for medical devices, and AI-enabled device software may also need lifecycle and change-control documentation. ([U.S. Food and Drug Administration][1])

---

# 1. Introduction

## 1.1 Purpose

This Software Requirements Specification sets out the functional, non-functional, data, AI, interface, validation, safety, security, and regulatory requirements for an **AI-powered dental prosthetic reconstruction platform**.

The system reconstructs anatomically and functionally plausible 3D dental structures from digital dentition that is degraded, fractured, incomplete, or worn.

The primary clinical scenario is:

```mermaid
flowchart LR
    A[Damaged/aged dentition] --> B[3D scan]
    B --> C[Tooth segmentation]
    C --> D[Degradation analysis]
    D --> E[Healthy-reference matching]
    E --> F[Morphology reconstruction]
    F --> G[Occlusal/biomechanical validation]
    G --> H[Clinician review]
    H --> I[CAD/CAM-ready restoration]
```

The system is aimed in particular at elderly patients, whose dentition may show significant:

* canine wear,
* Canine guidance,
* premolar wear,
* molar wear,
* incisal attrition,
* occlusal surface erosion,
* lateral and protrusive interference free,
* curve of spee and curve of wilson
* fractures,
* missing tooth regions,
* altered cusp morphology,
* altered interproximal geometry.

The system draws on healthy reference datasets to work out morphology that cannot reliably be recovered from the damaged scan alone.

### Critical design principle

The system **must not treat a younger, healthy tooth as a direct geometric template**.

Instead, healthy reference data provides statistical anatomical priors, while a patient's own preserved geometry carries more weight in the reconstruction than similarity to a demographic group.

This stops the system replacing anatomy that is clinically meaningful to the patient with some arbitrary "ideal" tooth.

---

## 1.2 Intended Audience

The SRS is intended for:

| Team                         | Primary responsibility                                 |
| ---------------------------- | ------------------------------------------------------ |
| Computer Vision Specialists  | Scan preprocessing, segmentation, registration         |
| 3D Mesh Processing Engineers | Mesh repair, correspondence, morphing, topology        |
| Dental Anatomy Modelers      | Anatomical priors, landmarks, occlusal morphology      |
| Machine Learning Architects  | AI model architecture, training, inference, monitoring |
| AI Agent Engineers           | Agent orchestration, contracts, conflict resolution    |
| Prosthodontists              | Clinical requirements and validation                   |
| Dental Technicians           | CAD/CAM and manufacturing workflow                     |
| Quality/Validation Agents    | Verification, validation, traceability                 |
| Regulatory Specialists       | Medical-device compliance                              |
| Cybersecurity Engineers      | PHI/ePHI protection and security controls              |
| Clinical Investigators       | Clinical performance studies                           |

---

# 1.3 Product Scope

The product provides an end-to-end digital workflow covering:

1. Scan ingestion.
2. Scan quality assessment.
3. Noise and artifact removal.
4. Coordinate normalization.
5. Individual tooth segmentation.
6. Tooth identification/numbering.
7. Wear and damage detection.
8. Severity quantification.
9. Anatomical landmark detection.
10. Healthy-reference retrieval.
11. 3D registration.
12. Patient/reference morphological comparison.
13. Missing-region estimation.
14. AI-based morphology generation.
15. Occlusal optimization.
16. Mesh validation.
17. Biomechanical simulation.
18. Human clinical review.
19. Version-controlled refinement.
20. CAD/CAM export.
21. Complete audit logging.

The system supports both:

* **partial-arch reconstruction**, and
* **full-arch reconstruction**.

It also supports reconstruction involving:

* natural teeth,
* existing crowns/restorations,
* removable denture teeth,
* implant-supported restorations where adequate imaging exists.

<!-- Replace denture with tooth reconstruction -->
<!-- Dentition identification before degradtion analysis -->

---

# 1.4 Definitions and Acronyms

### Dental terminology

| Term                  | Definition                                                                           |
| --------------------- | ------------------------------------------------------------------------------------ |
| Occlusal surface      | Functional chewing surface of posterior/anterior teeth contacting opposing dentition |
| Alveolar ridge        | Bony ridge supporting teeth or denture structures                                    |
| CEJ                   | Cementoenamel junction                                                               |
| Cusp                  | Anatomical elevation on a tooth crown                                                |
| Fossa                 | Depression on an occlusal tooth surface                                              |
| Fissure               | Developmental groove between anatomical structures                                   |
| Interproximal spacing | Space between adjacent teeth                                                         |
| Gingival margin       | Boundary between tooth and gingival tissue                                           |
| Papilla               | Gingival tissue occupying an interdental space                                       |
| Pontic                | Artificial tooth replacing a missing natural tooth in a fixed prosthesis             |
| Pontic design         | Geometry and tissue-contact configuration of an artificial tooth                     |
| Curve of Spee         | Anteroposterior curvature of the occlusal plane                                      |
| Curve of Wilson       | Mediolateral curvature of posterior occlusal surfaces                                |
| Intercuspal position  | Position of maximum intercuspation between upper and lower teeth                     |
| Centric relation      | Jaw relationship independent of tooth contact                                        |
| Attrition             | Tooth wear caused primarily by tooth-to-tooth contact                                |
| Abrasion              | Mechanical wear caused by external agents                                            |
| Erosion               | Chemical tooth-surface loss not primarily caused by bacteria                         |
| Abfraction            | Cervical tooth-surface loss associated with stress concentration                     |
| BEWE                  | Basic Erosive Wear Examination                                                       |
| TWI                   | Tooth Wear Index                                                                     |

### Technical terminology

| Acronym/Term             | Meaning                                                            |
| ------------------------ | ------------------------------------------------------------------ |
| AI                       | Artificial Intelligence                                            |
| ML                       | Machine Learning                                                   |
| CV                       | Computer Vision                                                    |
| CBCT                     | Cone-Beam Computed Tomography                                      |
| IOS                      | Intraoral Scanner                                                  |
| STL                      | Standard Tessellation Language                                     |
| OBJ                      | Wavefront 3D object format                                         |
| PLY                      | Polygon File Format                                                |
| DICOM                    | Digital Imaging and Communications in Medicine                     |
| SSM                      | Statistical Shape Model                                            |
| GAN                      | Generative Adversarial Network                                     |
| VAE                      | Variational Autoencoder                                            |
| CDM                      | Conditional Diffusion Model                                        |
| NeRF                     | Neural Radiance Field                                              |
| ICP                      | Iterative Closest Point                                            |
| CPD                      | Coherent Point Drift                                               |
| FEA                      | Finite Element Analysis                                            |
| CAD                      | Computer-Aided Design                                              |
| CAM                      | Computer-Aided Manufacturing                                       |
| PHI                      | Protected Health Information                                       |
| ePHI                     | Electronic Protected Health Information                            |
| Point-cloud registration | Alignment of two 3D point sets                                     |
| Procrustes analysis      | Shape alignment after translation, rotation and scaling            |
| Mesh morphing            | Controlled deformation of one mesh toward another                  |
| Mesh correspondence      | Mapping equivalent anatomical locations between meshes             |
| Generative model         | AI model capable of synthesizing new anatomical geometry           |
| Ground truth             | Clinically established reference against which output is evaluated |

---

# 2. Overall Description

## 2.1 Product Perspective

The platform is built as a **modular AI reconstruction pipeline**.

### High-level architecture

```mermaid
flowchart TD
    A["Scanner / CBCT Systems"] --> B["Agent Alpha<br/>Acquisition/Preprocess"]
    B --> C["Agent Beta<br/>Diagnosis/Classification"]
    C --> D["Agent Gamma<br/>Reference Matching"]
    D --> E["Agent Delta<br/>AI Reconstruction"]
    E --> F["Agent Epsilon<br/>Validation"]
    F --> G["Agent Zeta<br/>Integration/Packaging"]
    G --> H["Clinician Review + Approval"]
    H --> I["CAD/CAM / Manufacturing"]
```

The architecture allows individual AI models to be upgraded, validated, versioned, and rolled back independently of one another.

---

# 2.2 User Classes

### UC-01: Dental Technician

Primary activities:

* upload scans,
* inspect meshes,
* review proposed restorations,
* adjust manufacturing parameters,
* export CAD/CAM files.

### UC-02: Prosthodontist

Primary activities:

* approve/modify anatomical reconstruction,
* assess occlusion,
* review diagnostic evidence,
* approve final clinical model.

### UC-03: AI System Operator

Primary activities:

* monitor AI jobs,
* inspect failures,
* manage model versions,
* review agent conflicts,
* initiate reprocessing.

### UC-04: Validation/Quality Engineer

Primary activities:

* execute validation workflows,
* review automated test results,
* investigate failures,
* maintain traceability.

---

# 2.3 Operating Environment

## Minimum production environment

### GPU inference node

Recommended baseline:

* NVIDIA-class GPU with ≥24 GB VRAM
* ≥64 GB system RAM
* ≥16 CPU cores
* NVMe SSD
* CUDA-compatible inference stack
* containerized deployment

### High-volume environment

* GPU cluster
* Kubernetes-compatible orchestration
* distributed object storage
* GPU job queue
* model registry
* metadata database
* monitoring/observability stack.

### Cloud environment

The system supports:

* private cloud,
* HIPAA-capable cloud infrastructure where applicable,
* hybrid deployment,
* on-premises deployment for organisations that need to process patient data locally.

Under HIPAA's Security Rule, organisations must put in place appropriate administrative, physical, and technical safeguards to protect the confidentiality, integrity, and availability of ePHI. ([HHS.gov][2])

---

# 2.4 Design and Implementation Constraints

## Regulatory

The system must be developed using a medical-device lifecycle framework suited to its intended use.

Relevant frameworks include:

* ISO 13485:2016
* ISO 14971:2019
* IEC 62304
* applicable IEC/ISO cybersecurity requirements
* applicable usability engineering requirements
* jurisdiction-specific medical-device regulations.

ISO 13485 sets out the quality-management-system requirements for organisations that design and manufacture medical devices. ([ISO][3])

ISO 14971 sets out a systematic risk-management process for medical devices, covering hazard identification, risk evaluation, risk control, and ongoing monitoring through the product's life. ([ISO][4])

IEC 62304 sets out lifecycle requirements for medical-device software. ([IEC Webstore][5])

### United States

The regulatory strategy must not assume that the product will automatically qualify for 510(k) clearance.

The regulatory assessment must establish:

1. intended use,
2. indications for use,
3. whether the software function counts as a device,
4. the applicable product classification,
5. whether a predicate device is available,
6. the appropriate submission pathway.

The FDA identifies 510(k), De Novo, and PMA as possible pathways, depending on the device's classification and the circumstances. ([U.S. Food and Drug Administration][1])

The FDA's current AI/ML framework also calls for lifecycle management and a predetermined change-control plan for AI-enabled device software. ([U.S. Food and Drug Administration][1])

### Europe

The regulatory workstream must assess whether the following apply:

* EU MDR,
* software classification rules,
* clinical evaluation,
* post-market surveillance,
* CE-marking requirements.

---

# 3. System Features and Functional Requirements

# 3.1 Input Acquisition Module

## Functional requirements

### FR-AQ-001

The system must accept:

* STL,
* OBJ,
* PLY.

### FR-AQ-002

The system must support CBCT data supplied as DICOM.

### FR-AQ-003

The system must detect:

* corrupted files,
* non-manifold meshes,
* duplicate vertices,
* inverted normals,
* disconnected components,
* holes,
* extreme mesh density,
* scanner artifacts.

### FR-AQ-004

The system must produce an input-quality score from 0–100.

### FR-AQ-005

The system must detect missing anatomical regions.

### FR-AQ-006

The system must keep the original input data unchanged, so it remains available as permanent source evidence.

### FR-AQ-007

The system must normalize:

* units,
* orientation,
* coordinate systems,
* scale,
* mesh density.

### FR-AQ-008

The system must record where each scan came from (its provenance).

Example:

```json
{
  "scanner": "TRIOS",
  "format": "STL",
  "units": "mm",
  "source_resolution": "0.05mm",
  "coordinate_system": "scanner_native",
  "acquisition_timestamp": "2026-09-24T10:00:00Z"
}
```

3Shape's own documentation confirms that TRIOS and other lab scans can be exported as STL and PLY, with DCM also available within its ecosystem. ([3Shape Learning][6])

---

## Acceptance Criteria: Acquisition

The module shall pass when:

* ≥99.5% of valid supported files are successfully ingested.
* No source mesh is modified.
* Coordinate transformation is reversible.
* Scale error is <0.1%.
* Corrupted inputs are rejected rather than silently processed.
* Missing regions are explicitly marked.
* Every processed case receives a unique provenance record.

---

# 3.2 Anomaly Detection and Classification Module

## FR-AD-001

The system must segment individual teeth from full-arch scans.

Supported classes:

* central incisors,
* lateral incisors,
* canines,
* first premolars,
* second premolars,
* first molars,
* second molars,
* third molars where present.

## FR-AD-002

The system must assign a standard identifier to each tooth.

Recommended numbering abstraction:

```text
FDI
Universal
Palmer
Internal canonical identifier
```

## FR-AD-003

The system must classify:

* attrition,
* abrasion,
* erosion,
* abfraction,
* caries-associated surface loss,
* fracture,
* missing tooth,
* restoration,
* implant-supported component.

## FR-AD-004

Each classification must include:

```text
condition
confidence
affected_surface
severity
model_version
evidence_region
```

## FR-AD-005

The system must produce a 3D degradation heatmap.

Example:

```text
Blue       = preserved
Green      = minor deviation
Yellow     = moderate loss
Orange     = severe loss
Red        = missing/unreconstructable
```

## FR-AD-006

Where clinically appropriate, the system must calculate tooth-wear metrics, including:

* TWI-compatible measurements,
* BEWE-compatible scoring.

The software must clearly separate:

> **an algorithmically estimated score**

from

> **a clinician-confirmed clinical score**.

It must never present an AI estimate as though it were a clinician-confirmed diagnosis.

---

## Acceptance Criteria

On the locked validation set, the module must achieve:

* tooth segmentation Dice ≥0.95 for routine cases,
* tooth identification accuracy ≥98%,
* degradation classification sensitivity ≥90% for predefined target classes,
* no clinically significant false "preserved" classification in designated safety-critical regions,
* confidence calibration meeting the predetermined validation threshold.

Cases that fall below the confidence threshold must be sent for review.

---

# 3.3 Healthy Reference Database Module

## Age strata

The database must support:

| Group | Age   |
| ----- | ----- |
| A     | 20–25 |
| B     | 26–30 |
| C     | 31–35 |. ...
| D     | 70+   |

The database must hold metadata for:

* age,
* sex/gender metadata where ethically and legally appropriate,
* ancestry/ethnicity where legitimately collected,
* geographic population,
* tooth type,
* arch,
* side,
* occlusal class,
* restoration status,
* scan technology,
* scan resolution.

### Important data-governance requirement

"Ethnicity" must not be used as a crude, deterministic way of picking anatomy for a patient.

Instead, the system must treat anatomical variation as something probabilistic and continuous, rather than applying blanket assumptions to individual patients based on a category.

---

## FR-RD-001

Each reference scan must carry provenance information.

## FR-RD-002

All patient-derived reference data must be de-identified or pseudonymised in line with the approved data-governance protocol.

## FR-RD-003

The system must keep separate:

* training,
* validation,
* test,
* clinical evaluation

datasets.

## FR-RD-004

The same patient must never appear in both the training and evaluation partitions, since this could leak information between them.

## FR-RD-005

Reference models must be built for each tooth class.

---

# 3.4 Comparative Analysis Engine

## FR-CA-001

The engine must carry out coarse registration using:

* anatomical landmarks,
* arch geometry,
* tooth centroids.

## FR-CA-002

The engine must support:

* Procrustes alignment,
* ICP,
* CPD.

## FR-CA-003

The system must calculate:

```text
reference mesh
       -
patient mesh
       =
deviation field
```

## FR-CA-004

The engine must classify geometry into:

### Preserved region

The patient's original geometry is judged reliable with high confidence.

### Partially degraded region

Original morphology is present but incomplete.

### Fully degraded region

Reference-driven reconstruction is required.

### Missing region

Geometry cannot be worked out directly from the patient scan.

---

# 3.5 AI Reconstruction Core

## 3.5.1 Model Architecture

The architecture must support experimentation with:

### Option A: Conditional Diffusion

Input:

```text
patient geometry
+
tooth identity
+
arch geometry
+
reference embedding
+
wear mask
```

Output:

```text
restored tooth geometry
+
uncertainty field
```

### Option B: VAE

Useful for learning a latent space that captures anatomical morphology.

### Option C: GAN

Useful for generating population-specific shapes, provided a sufficiently large training dataset is available.

### Option D: NeRF / neural rendering

May be used for reconstruction or view-consistency tasks, but must not automatically be treated as the final representation used for manufacturing.

### Preferred architecture

A hybrid system is recommended:

```text
SSM / anatomical prior
          +
patient-specific mesh
          +
conditional generative model
          +
geometric constraints
          +
occlusal optimizer
          +
deterministic validator
```

---

# 3.5.2 Anatomical Constraints

Generated geometry must respect:

### Occlusion

* occlusal plane,
* opposing tooth relationships,
* intercuspal position,
* centric-relation constraints where clinical data are available.

### Arch geometry

* Curve of Spee,
* Curve of Wilson,
* arch width,
* arch length,
* tooth-to-tooth relationship.

### Soft-tissue interfaces

Where soft-tissue geometry is available:

* gingival margin,
* papilla,
* emergence profile,
* pontic tissue contact.

### Root geometry

Root reconstruction must only be switched on when the imaging and the intended clinical use provide enough evidence to support it.

The system must not invent clinically critical root anatomy just because a generative model is capable of producing something that looks plausible.

---

# 3.5.3 User-Adjustable Parameters

The user must be able to select:

### Restoration target

```text
Patient-preserving
Population-normalized
Age-adjusted
Aesthetic-biased
Functional-biased
```

### Morphological age target

Example:

```text
30-year morphology
40-year morphology
50-year morphology
Patient-specific morphology
```

However this age target should be understood as a **morphological prior** — a guide for shape — not as a clinical claim that the patient's teeth ought to resemble those of someone that age.

### Manufacturing parameters

* minimum thickness,
* cement gap,
* milling offset,
* printer compensation,
* material-specific allowance.

---

# 3.5.4 Reconstruction Output

Every AI-generated region must include:

```json
{
  "tooth_id": "46",
  "reconstruction_confidence": 0.94,
  "reference_population": "31-50",
  "preserved_geometry_ratio": 0.61,
  "synthetic_geometry_ratio": 0.39,
  "model_version": "restoration-diffusion-2.4.1",
  "uncertainty_map": "..."
}
```

---

# 3.5.5 Acceptance Criteria

The reconstruction engine must:

* produce watertight geometry,
* contain no self-intersections,
* preserve high-confidence patient geometry,
* satisfy predefined occlusal constraints,
* satisfy manufacturing thickness constraints,
* generate uncertainty maps,
* reject low-confidence reconstructions.

For referenceable test cases, the engineering target is:

> **<100 µm geometric deviation from the established ground-truth reference in predefined evaluable regions.**

This is a **validation target** to aim for during development, not a promise about clinical performance.

---

# 3.6 Validation and Refinement Interface

## FR-VR-001

The system must calculate:

* mean surface distance,
* RMS surface distance,
* Hausdorff distance,
* 95th-percentile Hausdorff distance,
* curvature deviation,
* cusp-position deviation,
* occlusal contact deviation.

## FR-VR-002

The system must simulate occlusal contacts.

## FR-VR-003

Where validated material and loading models exist, the system must support FEA.

Output must include:

* contact pressure,
* displacement,
* stress,
* strain,
* high-load regions.

## FR-VR-004

The system must automatically reject:

* self-intersecting meshes,
* open manufacturing surfaces,
* impossible tooth penetration,
* excessive occlusal interference,
* invalid thickness,
* disconnected components.

---

# Human-in-the-Loop Protocol

The AI produces:

```mermaid
flowchart TD
    A["AI proposal"] --> B["Automated safety gate"]
    B --> C["Confidence assessment"]
    C --> D["Clinical reviewer"]
    D --> E["Approve / Modify / Reject"]
    E --> F["Version checkpoint"]
```

An AI-generated restoration must never be released for clinical manufacturing purely because it passed a geometric validator.

Approval by a qualified professional is mandatory before clinical deployment, unless a separate regulatory strategy explicitly validates a different workflow.

This mirrors the safety approach taken by other commercial dental AI systems — for example, Relu's documentation states that its AI outputs need review by a qualified dental professional before clinical use or manufacturing. ([Relu Help][7])

---

# 4. External Interface Requirements

## 4.1 Hardware Interfaces

The system must support an abstraction layer for:

* 3Shape,
* Dentsply Sirona,
* iTero,
* generic open-format scanners.

Vendor-specific integration must only be built through documented, authorised interfaces.

3Shape currently documents STL/PLY export workflows for its dental systems, while Dentsply Sirona documents STL-based workflows and compatibility with systems including exocad and 3Shape Dental System. ([3Shape Learning][6])

---

# 4.2 Software Interfaces

### Input

```text
STL
OBJ
PLY
DICOM
```

### Output

```text
STL
OBJ
PLY
DICOM-derived structures where appropriate
STEP/ISO 10303 where the selected downstream CAD/CAM workflow supports it
```

The system must draw a clear line between:

> **a native interchange format**

and

> **a validated manufacturing format**.

A file that is technically valid in its format does not, on its own, prove it is clinically or manufacturing compatible.

---

# 4.3 CAD Interfaces

Target integrations:

* exocad,
* Dental Wings,
* Blender-based workflows,
* other validated dental CAD/CAM platforms.

The integration layer must preserve:

* units,
* coordinate system,
* tooth IDs,
* restoration metadata,
* manufacturing parameters,
* model version,
* validation status.

---

# 4.4 Communication Interfaces

### REST

For:

* job creation,
* model retrieval,
* agent communication,
* status monitoring,
* metadata.

### WebSocket

For:

* real-time review,
* job status,
* collaborative annotations,
* agent events.

Example:

```http
POST /api/v1/reconstruction
GET  /api/v1/reconstruction/{caseId}
GET  /api/v1/reconstruction/{caseId}/validation
POST /api/v1/reconstruction/{caseId}/approve
POST /api/v1/reconstruction/{caseId}/reject
```

---

# 5. Non-Functional Requirements

## 5.1 Performance

### NFR-PERF-001

Target reconstruction latency:

> **<15 minutes per full arch**

on the defined production GPU configuration.

### NFR-PERF-002

Segmentation target:

<60 seconds/full arch.

### NFR-PERF-003

Reference matching:

<60 seconds/full arch.

### NFR-PERF-004

Validation:

<3 minutes/full arch, excluding long-running FEA simulations.

---

# 5.2 Accuracy

### NFR-ACC-001

Referenceable reconstruction regions must target:

> <100 µm deviation from validated ground truth.

### NFR-ACC-002

The system must report confidence intervals and uncertainty rather than presenting every generated surface as equally reliable.

### NFR-ACC-003

Accuracy must be reported separately for:

* incisors,
* canines,
* premolars,
* molars,
* partial degradation,
* complete degradation,
* missing teeth.

---

# 5.3 Security

Requirements:

* TLS 1.3 or approved equivalent for network communication.
* Encryption at rest.
* Role-based access control.
* MFA for privileged accounts.
* immutable audit logs.
* key management.
* data-retention policies.
* secure deletion.
* vulnerability management.
* software bill of materials.
* model provenance.

Where the system handles regulated ePHI and the organisation is subject to HIPAA, HIPAA controls must be applied. ([HHS.gov][2])

---

# 5.4 Scalability

The system must support:

```text
1 case
      ↓
10 concurrent cases
      ↓
100 concurrent cases
      ↓
GPU cluster
```

The orchestration layer must automatically schedule jobs based on:

* GPU availability,
* priority,
* memory requirements,
* model version,
* case size.

---

# 5.5 Reliability

### NFR-REL-001

Every generative reconstruction must go through a deterministic validation stage.

### NFR-REL-002

If the generative model fails, the system must fall back to:

```text
patient geometry
       ↓
SSM reconstruction
       ↓
template morphing
       ↓
deterministic mesh repair
```

### NFR-REL-003

The system must never manufacture geometry simply because an AI model produced an output.

---

# 5.6 Explainability

For each reconstructed region, the system must expose:

* source patient geometry,
* reference geometry,
* generated geometry,
* preserved geometry,
* synthetic geometry,
* confidence,
* uncertainty,
* validation metrics,
* model version.

The FDA's current AI/ML guidance places emphasis on lifecycle management, performance documentation, and transparency for AI-enabled medical-device software. ([U.S. Food and Drug Administration][8])

---

# 6. AI Agent Team Task Decomposition

# Agent Alpha: Preprocessing

### Responsibilities

* ingest scans,
* validate files,
* remove noise,
* normalize scale,
* normalize orientation,
* repair non-clinical mesh defects,
* segment candidate anatomical regions.

### Input

```json
{
  "scan_files": [],
  "scanner_metadata": {},
  "patient_case_id": "..."
}
```

### Output

```json
{
  "normalized_mesh": "...",
  "quality_score": 96,
  "missing_regions": [],
  "segmentation_candidates": []
}
```

### Mandatory acceptance criteria

* no corrupted input accepted,
* scale validated,
* mesh topology validated,
* provenance retained.

---

# Agent Beta: Diagnosis

### Responsibilities

* tooth classification,
* tooth numbering,
* anomaly classification,
* wear severity,
* affected-region mapping.

### Input

Alpha output.

### Output

```json
{
  "teeth": [
    {
      "id": "46",
      "type": "molar",
      "conditions": ["attrition"],
      "severity": 3,
      "confidence": 0.97
    }
  ]
}
```

### Acceptance criteria

* validated tooth segmentation,
* calibrated classification confidence,
* safety-critical ambiguity routed to human review.

---

# Agent Gamma: Matching

### Responsibilities

* query reference database,
* select candidate references,
* perform registration,
* construct statistical shape priors,
* calculate morphological similarity.

### Output

```json
{
  "reference_candidates": [],
  "best_reference": "...",
  "shape_embedding": "...",
  "registration_error": 0.041
}
```

### Acceptance criteria

* registration convergence,
* reproducible matching,
* no demographic variable used as sole anatomical determinant.

---

# Agent Delta: Generation

### Responsibilities

* reconstruct missing morphology,
* preserve valid patient geometry,
* generate anatomical surfaces,
* optimize occlusion,
* produce uncertainty maps.

### Input

```text
patient mesh
+
degradation map
+
reference shape
+
SSM
+
occlusion constraints
```

### Output

```text
candidate restoration mesh
+
confidence map
+
uncertainty map
```

### Acceptance criteria

* valid topology,
* anatomical constraints satisfied,
* thickness constraints satisfied,
* confidence produced,
* deterministic safety gate passed.

---

# Agent Epsilon: Validation

### Responsibilities

* geometric verification,
* occlusion simulation,
* FEA,
* manufacturing validation,
* regulatory traceability.

### Output

```json
{
  "geometry_valid": true,
  "occlusion_valid": true,
  "manufacturing_valid": true,
  "clinical_review_required": true,
  "overall_status": "PASS_FOR_CLINICAL_REVIEW"
}
```

### Acceptance criteria

A reconstruction must not reach the manufacturing stage if:

* geometry is invalid,
* confidence is below threshold,
* required clinical information is missing,
* safety constraints fail.

---

# Agent Zeta: Integration

### Responsibilities

* pipeline orchestration,
* dependency management,
* agent conflict resolution,
* checkpointing,
* model packaging,
* audit logging.

### Conflict example

```text
Alpha: tooth boundary = region A
Beta: tooth boundary = region B
Gamma: reference requires region C
```

Zeta must not simply pick one result at random.

Instead, it must follow a conflict-resolution policy:

```text
confidence comparison
        ↓
geometric consistency
        ↓
clinical safety rule
        ↓
reprocessing
        ↓
human review if unresolved
```

---

# 7. Data Requirements

# 7.1 Training Dataset

The figures below are **engineering dataset targets for initial development**, not universally agreed scientific minimums.

## Initial target

| Age group | Minimum development target | Preferred target |
| --------- | -------------------------: | ---------------: |
| 18–30     |        500 complete arches |           1,000+ |
| 31–50     |        500 complete arches |           1,000+ |
| 51–70     |        500 complete arches |           1,000+ |
| 70+       |        500 complete arches |           1,000+ |
| **Total** |                  **2,000** |       **4,000+** |

For rare pathological/degradation classes, the dataset must additionally target:

* ≥200 affected teeth/class for development,
* ≥100 independent teeth/class for locked testing,
* preferably multi-site acquisition.

The dataset must be expanded whenever confidence intervals remain too wide for the intended clinical claim.

---

# 7.2 Population Diversity

Dataset stratification must take into account:

* sex/gender where relevant and ethically collected,
* age,
* ancestry/ethnicity where lawfully available,
* geography,
* scanner manufacturer,
* scanner generation,
* acquisition protocol,
* dentition status,
* restoration prevalence.

The aim is **representative performance**, not equal demographic sampling purely for its own sake.

---

# 7.3 Annotation Standards

Required landmarks:

### Crown

* cusp tips,
* incisal edge,
* central groove,
* fossae,
* marginal ridges,
* fissures,
* contact points.

### Root

* apex,
* root centroid,
* root bifurcation/trifurcation where visible.

### Cervical

* CEJ,
* gingival margin.

### Arch

* midline,
* occlusal plane,
* arch curve,
* molar relationship.

---

# 7.4 Annotation Format

Example:

```json
{
  "tooth_id": "46",
  "landmarks": {
    "mesiobuccal_cusp": [x,y,z],
    "distobuccal_cusp": [x,y,z],
    "mesiolingual_cusp": [x,y,z],
    "distolingual_cusp": [x,y,z],
    "central_fossa": [x,y,z],
    "cej": []
  }
}
```

Each annotation must include:

* annotator ID,
* annotation version,
* timestamp,
* confidence,
* adjudication status.

---

# 7.5 Synthetic Data Augmentation

Synthetic degradation must simulate:

* uniform occlusal wear,
* localized cusp loss,
* incisal wear,
* random fractures,
* partial tooth loss,
* scan holes,
* scanner noise,
* mesh decimation,
* incomplete interproximal scans.

The system must never be trained on synthetic degradation alone.

Synthetic cases are there to supplement real clinical cases, not replace them.

---

# 8. Regulatory and Compliance Requirements

## 8.1 FDA Strategy

The regulatory workstream must determine whether the intended software function counts as a medical device and, if so, work out the appropriate pathway.

Under the FDA's current digital-health framework, software can fall within the definition of a device except where a specific function is excluded, and AI-enabled device software may be subject to premarket review. ([U.S. Food and Drug Administration][1])

Where applicable, the regulatory package must contain:

* intended use,
* indications for use,
* risk analysis,
* software architecture,
* software requirements,
* verification evidence,
* validation evidence,
* cybersecurity documentation,
* AI/ML lifecycle documentation,
* model-performance evidence,
* data-management documentation,
* human-factors evidence.

The FDA's software submission guidance says documentation should match the level of risk in the software and support any safety or effectiveness claims made about it. ([U.S. Food and Drug Administration][9])

---

# 8.2 ISO 13485

The development organisation must maintain an ISO 13485-aligned quality management system covering:

* design controls,
* document control,
* supplier control,
* change control,
* CAPA,
* complaint handling,
* production controls,
* validation.

ISO 13485 remains the current ISO edition, according to ISO's 2026 listing. ([ISO][3])

---

# 8.3 ISO 14971

Risk management must identify:

```mermaid
flowchart TD
    A[Hazard] --> B[Sequence of events]
    B --> C[Hazardous situation]
    C --> D[Harm]
    D --> E[Risk estimation]
    E --> F[Risk control]
    F --> G[Residual risk]
```

Example:

**Hazard:** the AI generates an excessive molar cusp height.

**Hazardous situation:** the generated crown is accepted without the problem being noticed.

**Potential harm:** premature occlusal contact, or a functional complication.

**Control:**

* cusp-height limit,
* opposing-tooth simulation,
* automated collision test,
* clinician approval.

---

# 8.4 IEC 62304

Software development must include:

* software requirements,
* architecture,
* unit implementation,
* unit verification,
* integration testing,
* system testing,
* maintenance,
* configuration management.

IEC 62304 sets out the lifecycle framework for developing and maintaining medical-device software. ([IEC Webstore][5])

---

# 8.5 Clinical Validation

Clinical validation must use independent cases that were not used during model development.

Recommended design:

### Phase 1: Retrospective technical validation

Compare the AI's reconstructions against known, high-quality reference anatomy.

### Phase 2: Blinded expert evaluation

Several prosthodontists independently score:

* anatomical plausibility,
* occlusion,
* morphology,
* clinical acceptability.

### Phase 3: Prospective workflow validation

Measure:

* reconstruction accuracy,
* clinician modification rate,
* manufacturing success,
* time saved,
* failure rate.

### Phase 4: Post-market monitoring

Monitor:

* reconstruction failures,
* corrections,
* complaints,
* manufacturing deviations,
* model drift,
* demographic performance differences.

---

# 9. Traceability Framework

## 9.1 Requirement Traceability Matrix

Priority:

* **M** = Mandatory
* **D** = Desirable
* **F** = Future

Verification:

* **UT** = Unit Test
* **IT** = Integration Test
* **ST** = System Test
* **CV** = Clinical Validation
* **PV** = Performance Validation
* **RV** = Regulatory Verification

| ID           | Requirement                       | Priority | Agent         | Verification |
| ------------ | --------------------------------- | -------- | ------------- | ------------ |
| FR-AQ-001    | STL/OBJ/PLY ingestion             | M        | Alpha         | UT/IT        |
| FR-AQ-002    | DICOM CBCT ingestion              | M        | Alpha         | IT           |
| FR-AQ-003    | Mesh integrity detection          | M        | Alpha         | UT/ST        |
| FR-AQ-004    | Input quality score               | M        | Alpha         | PV           |
| FR-AQ-005    | Missing-region detection          | M        | Alpha         | ST/CV        |
| FR-AD-001    | Tooth segmentation                | M        | Beta          | CV           |
| FR-AD-002    | Tooth numbering                   | M        | Beta          | CV           |
| FR-AD-003    | Wear classification               | M        | Beta          | CV           |
| FR-AD-004    | Confidence output                 | M        | Beta          | PV           |
| FR-AD-005    | Degradation heatmap               | D        | Beta          | ST           |
| FR-AD-006    | TWI/BEWE estimation               | M        | Beta          | CV           |
| FR-RD-001    | Reference provenance              | M        | Gamma         | UT/RV        |
| FR-RD-002    | De-identification                 | M        | Gamma/Zeta    | IT/RV        |
| FR-RD-003    | Dataset partitioning              | M        | Gamma         | RV           |
| FR-CA-001    | Landmark registration             | M        | Gamma         | UT           |
| FR-CA-002    | CPD/Procrustes                    | M        | Gamma         | PV           |
| FR-CA-003    | Deviation mapping                 | M        | Gamma         | ST           |
| FR-CA-004    | Preserved/degraded classification | M        | Gamma         | CV           |
| FR-GEN-001   | Generative reconstruction         | M        | Delta         | CV           |
| FR-GEN-002   | Patient geometry preservation     | M        | Delta         | CV           |
| FR-GEN-003   | Occlusal constraints              | M        | Delta/Epsilon | CV           |
| FR-GEN-004   | Uncertainty map                   | M        | Delta         | PV           |
| FR-GEN-005   | User morphology controls          | D        | Delta         | ST           |
| FR-VR-001    | Hausdorff metrics                 | M        | Epsilon       | UT           |
| FR-VR-002    | Occlusion simulation              | M        | Epsilon       | CV           |
| FR-VR-003    | FEA                               | D        | Epsilon       | PV/CV        |
| FR-VR-004    | Invalid mesh rejection            | M        | Epsilon       | UT/ST        |
| FR-INT-001   | Agent orchestration               | M        | Zeta          | IT           |
| FR-INT-002   | Conflict resolution               | M        | Zeta          | ST           |
| FR-INT-003   | Version checkpointing             | M        | Zeta          | IT/RV        |
| NFR-PERF-001 | <15 min/full arch                 | M        | Zeta          | PV           |
| NFR-ACC-001  | <100 µm target                    | M        | Delta/Epsilon | CV           |
| NFR-SEC-001  | Encryption                        | M        | Zeta          | RV           |
| NFR-SEC-002  | Audit logging                     | M        | Zeta          | RV           |
| NFR-REL-001  | Deterministic safety gate         | M        | Epsilon       | ST           |
| NFR-SCAL-001 | Parallel jobs                     | D        | Zeta          | PV           |

---

# 10. Module-Level Acceptance Matrix

| Module             | Pass condition                                             |
| ------------------ | ---------------------------------------------------------- |
| Acquisition        | Valid files ingested with no source-data corruption        |
| Preprocessing      | Valid watertight normalized processing representation      |
| Segmentation       | Valid tooth instances and confidence scores                |
| Diagnosis          | Degradation classification meets locked validation targets |
| Reference Database | Provenance and de-identification verified                  |
| Matching           | Registration error below predetermined threshold           |
| Reconstruction     | Anatomical constraints satisfied                           |
| Occlusion          | No prohibited collision/contact pattern                    |
| Manufacturing      | Mesh and thickness rules satisfied                         |
| Validation         | All mandatory automated gates pass                         |
| Human Review       | Qualified reviewer approval recorded                       |
| Export             | File opens successfully in validated target workflow       |
| Audit              | Complete immutable provenance trail exists                 |

---

# 11. Safety Architecture

The system implements **three independent safety layers**.

## Layer 1: AI confidence

```text
Is the model confident?
```

## Layer 2: Geometric validation

```text
Is the geometry physically valid?
```

## Layer 3: Clinical validation

```text
Is the proposed restoration clinically acceptable?
```

A high confidence score must never let an AI reconstruction skip Layer 2 or Layer 3.

---

# 12. Reconstruction Confidence Classification

|     Score | Status   | Action                                 |
| --------: | -------- | --------------------------------------- |
|     ≥0.95 | High     | Automated validation + clinical review |
| 0.85–0.95 | Moderate | Enhanced clinical review               |
| 0.70–0.85 | Low      | Mandatory manual reconstruction/review |
|     <0.70 | Very low | AI reconstruction rejected             |

These are **starting engineering thresholds**. They must be confirmed or adjusted through validation, and should not be treated as clinically proven values as they stand.

---

# 13. Model Governance

Every model must have:

```text
Model ID
Version
Training dataset version
Training date
Architecture
Hyperparameters
Validation dataset
Performance metrics
Known limitations
Approved use cases
Regulatory status
```

Example:

```text
REST-DIFF-0024
Version: 2.4.1
Training: DATASET-2026-08
Validation: VAL-2026-09
Status: CLINICAL-REVIEW-ONLY
```

---

# 14. AI Agent Contract

Every agent must implement:

```json
{
  "agent_id": "...",
  "agent_version": "...",
  "input_schema_version": "...",
  "output_schema_version": "...",
  "case_id": "...",
  "status": "SUCCESS",
  "confidence": 0.96,
  "warnings": [],
  "errors": [],
  "processing_time_ms": 1234,
  "model_version": "...",
  "provenance": {}
}
```

An agent must never quietly change another agent's output.

---

# 15. Failure Handling

## Failure Type A: Bad scan

```text
Reject
→ Explain missing/invalid data
→ Request rescanning
```

## Failure Type B: Poor segmentation

```text
Retry
→ alternate segmentation model
→ manual review
```

## Failure Type C: Poor reference match

```text
Expand reference search
→ population-level SSM
→ uncertainty increase
→ clinical review
```

## Failure Type D: Generative model failure

```mermaid
flowchart TD
    A[Generative model] -->|FAILED| B[SSM/template reconstruction]
    B --> C[Deterministic validation]
```

## Failure Type E: Clinical inconsistency

```mermaid
flowchart TD
    A[AI output] -->|Validation failure| B[REJECT]
    B --> C[Clinical review]
```

---

# 16. Sample End-to-End Data Flow

```mermaid
flowchart TD
    P([PATIENT]) --> S[Intraoral Scan]
    S -->|STL/PLY/OBJ| A[ALPHA<br/>Preprocessing]
    A -->|Clean 3D Mesh| B[BETA<br/>Diagnosis]
    B -->|Wear/Damage Map| G[GAMMA<br/>Matching]
    G -->|Healthy Priors| D[DELTA<br/>Reconstruction]
    D -->|AI Restoration| E[EPSILON<br/>Validation]
    E -->|PASS / FAIL| Z[ZETA<br/>Integration]
    Z --> C[Clinician Approval]
    C --> M([CAD/CAM])
```

---

# 17. Clinical Safety Rules

The following are hard safety rules.

### CSR-001

The system must never replace missing anatomy on the strength of a demographic assumption alone.

### CSR-002

A patient's preserved geometry must take priority over population priors, unless an authorised user explicitly overrides this.

### CSR-003

Uncertainty must rise as the proportion of synthetic geometry rises.

### CSR-004

Where clinical information is missing, the system must record it as:

```text
UNKNOWN
```

rather than guessing at a fact.

### CSR-005

Throughout the data model, the system must clearly distinguish between:

```text
Observed
Inferred
Generated
Clinician-confirmed
```

### CSR-006

The system must never quietly invent root anatomy where CBCT, or another clinically adequate source, is unavailable.

### CSR-007

No model may be released for manufacturing unless every mandatory validation gate has passed.

---

# 18. Comparable Systems and Differentiation

## DentalMonitoring

DentalMonitoring uses AI to analyse intraoral images and scans for orthodontic monitoring, and has introduced SmartSTL workflows for producing manufacturing-ready STL files from remote scans. Its stated focus is mainly monitoring and automating orthodontic workflow, rather than reconstructing heavily degraded natural dentition. ([DentalMonitoring][10])

**Proposed differentiation:**

```text
DentalMonitoring
→ monitoring / orthodontic workflow

Proposed system
→ damaged morphology reconstruction
→ healthy-reference anatomical inference
→ restorative geometry
```

## Relu

Relu offers AI-based dental planning, including CBCT segmentation, individual tooth segmentation, digital-impression segmentation, and alignment of CBCT, intraoral, and facial scans. ([Relu][11])

**Proposed differentiation:**

```text
Relu
→ segmentation + planning

Proposed system
→ degradation-aware morphology reconstruction
```

## DeepCare

DeepCare offers AI-assisted diagnosis, CBCT segmentation, 3D reconstruction, and implant-guide planning. ([DeepCare][12])

**Proposed differentiation:**

```text
DeepCare
→ diagnostic / segmentation / treatment-planning AI

Proposed system
→ patient-specific restorative reconstruction
→ statistical healthy-dentition priors
→ tooth-wear-aware morphology synthesis
```

These products are best thought of as **adjacent digital-dentistry systems**, rather than direct equivalents of this one.

---

# 19. Key System Design Principle

The central reconstruction model should follow:

```mermaid
flowchart TD
    H([Healthy Population]) --> SSM[Statistical Shape Model]
    SSM --> PG[Preserved Geometry]
    PS([Patient Scan]) --> PG
    PG --> W[Wear/Damage Map]
    W --> CG[Conditional Generator]
    CG --> AC[Anatomical Constraints]
    AC --> OO[Occlusal Optimization]
    OO --> DV[Deterministic Validation]
    DV --> CR[Clinical Review]
    CR --> FR([Final Restoration])
```

The system is best understood as **constrained anatomical reconstruction**, not as simple AI image or mesh generation.

---

# 20. Final System Acceptance Criteria

The complete platform is ready for controlled clinical validation only once every item below is satisfied:

### Data

* [ ] Dataset provenance established.
* [ ] Patient data de-identified/pseudonymized according to approved protocol.
* [ ] Training/test leakage excluded.
* [ ] Demographic and scanner diversity documented.

### AI

* [ ] Segmentation validated.
* [ ] Diagnosis validated.
* [ ] Reference matching validated.
* [ ] Reconstruction validated.
* [ ] Model uncertainty calibrated.
* [ ] Model versions frozen for clinical validation.

### Geometry

* [ ] No self-intersections.
* [ ] No non-manifold manufacturing surfaces.
* [ ] Minimum thickness validated.
* [ ] Occlusal collision checks passed.
* [ ] Coordinate system verified.

### Clinical

* [ ] Prosthodontist review workflow implemented.
* [ ] Human override supported.
* [ ] Clinical reviewer identity recorded.
* [ ] Clinical validation protocol approved.
* [ ] Failure modes documented.

### Regulatory

* [ ] Intended use finalized.
* [ ] Regulatory classification assessed.
* [ ] Risk-management file established.
* [ ] Software lifecycle documentation established.
* [ ] QMS controls implemented.
* [ ] Cybersecurity documentation established.

### Manufacturing

* [ ] Exported STL/OBJ/other validated format opens correctly.
* [ ] CAD/CAM interoperability tested.
* [ ] Manufacturing tolerances verified.
* [ ] Material-specific constraints validated.

---

# 21. Recommended Requirement Hierarchy

For an autonomous AI-agent development team to implement this, requirements are organised as:

```mermaid
flowchart TD
    L0[L0: Clinical User Need] --- L1[L1: System Requirement]
    L1 --- L2[L2: Module Requirement]
    L2 --- L3[L3: Agent Requirement]
    L3 --- L4[L4: Model Requirement]
    L4 --- L5[L5: Algorithm Requirement]
    L5 --- L6[L6: Verification Requirement]
    L6 --- L7[L7: Clinical Validation Evidence]
```

Example:

```mermaid
flowchart TD
    N["Clinical Need:<br/>Restore worn molar morphology"] --> SR["System Requirement:<br/>Generate patient-specific replacement morphology"]
    SR --> MO["Module:<br/>AI Reconstruction"]
    MO --> AG["Agent:<br/>Delta"]
    AG --> ML["Model:<br/>Conditional diffusion + SSM"]
    ML --> AL["Algorithm:<br/>Cusp/fossa reconstruction"]
    AL --> VE["Verification:<br/>Surface-distance + occlusion test"]
    VE --> CV["Clinical Validation:<br/>Expert prosthodontist assessment"]
```

This hierarchy gives the bidirectional traceability needed to trace from clinical need → software requirement → AI model → test → clinical evidence, and back again.

---

## 22. Regulatory and Engineering Reference Baseline

This SRS should be kept up to date against the current regulatory baseline as development proceeds, rather than treated as a fixed, permanent regulatory interpretation. The FDA's current digital-health resources include AI-enabled medical-device guidance, cybersecurity guidance, and its January 2026 Clinical Decision Support guidance. ([U.S. Food and Drug Administration][8])

Core standards/frameworks for the development baseline include:

* **ISO 13485:2016**: medical-device quality management. ([ISO][3])
* **ISO 14971:2019**: medical-device risk management. ([ISO][4])
* **IEC 62304:2006+A1:2015**: medical-device software lifecycle. ([IEC Webstore][13])
* **HIPAA Security Rule**, where applicable to the organisation's handling of ePHI. ([HHS.gov][2])
* FDA AI/ML medical-device lifecycle and Good Machine Learning Practice principles. ([U.S. Food and Drug Administration][1])

### Important implementation distinction

The **<15-minute reconstruction target** and the **<100-µm geometric target** set out in this SRS are engineering goals for the system, not claims that the finished clinical product will automatically meet them. Those claims can only be established through controlled verification and clinical validation, carried out to a pre-agreed protocol.

Likewise, a successful geometric reconstruction does not, by itself, prove clinical safety, effectiveness, biocompatibility, or suitability for manufacturing.

[1]: https://www.fda.gov/medical-devices/digital-health-center-excellence/artificial-intelligence-enabled-medical-devices"Artificial Intelligence-Enabled Medical Devices | FDA"
[2]: https://www.hhs.gov/hipaa/for-professionals/security/index.html"The Security Rule | HHS.gov"
[3]: https://www.iso.org/standard/59752.html"ISO 13485:2016 - Medical devices: Quality management systems: Requirements for regulatory purposes"
[4]: https://www.iso.org/standard/72704.html"ISO 14971:2019 - Medical devices: Application of risk management to medical devices"
[5]: https://webstore.iec.ch/en/publication/6792"IEC 62304:2006 | IEC"
[6]: https://learn.3shape.com/en/support/all-products/3shape-dental-system/3shape-dental-system/how-to/how-to-export-scans-in-stl-or-ply-format-from-dental-manager"Learning & Support 3Shape"
[7]: https://help.relu.ai/en/articles/11867830-relu-automate-manual"Relu® Automate Manual | Relu Help Center"
[8]: https://www.fda.gov/medical-devices/digital-health-center-excellence/guidances-digital-health-content"Guidances with Digital Health Content | FDA"
[9]: https://www.fda.gov/medical-devices/premarket-notification-510k/special-considerations-510ks"Special Considerations for 510(k)s | FDA"
[10]: https://go.dental-monitoring.com/smartstl"SmartSTL | DentalMonitoring"
[11]: https://www.relu.ai/products/engine"Relu® Engine | AI CBCT Segmentation For Developers"
[12]: https://www.deepcare.com/Solution"DeepCare"
[13]: https://webstore.iec.ch/en/publication/22794"IEC 62304:2006+AMD1:2015 CSV | IEC"
