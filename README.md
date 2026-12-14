<div align="center">

<img src="frontend/public/assets/logo.png" width="280" alt="Spektra Logo">

### AI-Powered Educational Accessibility

**Making educational materials accessible, one color at a time.**

English | [Türkçe](README_TR.md)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine_Learning-K--Means-F7931E?style=for-the-badge)
![Accessibility](https://img.shields.io/badge/Accessibility-Human_Centered_AI-00897B?style=for-the-badge)

**Developed by Team ArKhe**

Gençlik 2053 AI & Innovation Hackathon · December 2026 · Türkiye

[ArKheLab](https://github.com/ArKheLab) · [Turkish Documentation](README_TR.md)

</div>

---

## Overview

Spektra is an AI-powered educational accessibility application
designed to help students with red-green color vision deficiency
interpret educational materials, charts, graphs, and diagrams
more independently.

Unlike conventional color filters that modify an entire image,
Spektra identifies visually conflicting colors and selectively
replaces them with distinguishable alternatives while preserving
unaffected colors.

The application combines machine learning, perceptual color analysis,
image processing, and generative AI to improve access to existing
educational resources.

> A sustainable future is one where no one is left behind.

---

## Application Preview

<div align="center">

<img src="collab/reports/arayuz.png" width="100%" alt="Spektra application interface">

*Original and corrected charts displayed alongside AI-generated
explanations and extracted data.*

</div>

---

## The Problem

Educational materials frequently rely on color-coded information
to communicate important concepts.

For individuals with red-green color vision deficiency,
charts using visually similar red and green colors can be
difficult to interpret.

This creates unnecessary barriers when reading:

- Lecture slides
- Scientific diagrams
- Line charts
- Bar charts
- Pie charts
- Educational PDFs
- Research materials

Students may need assistance from others or may be forced
to estimate information that should be independently accessible.

Spektra aims to reduce these barriers without requiring educators
to recreate existing educational materials.

---

## Our Solution

Spektra provides a selective color correction pipeline combined
with optional AI-powered visual interpretation.

### 1. Upload

Users upload educational materials in PNG, JPEG, or PDF format.

- Maximum file size: 20 MB
- Maximum PDF length: 5 pages

### 2. Detect Conflicting Colors

The dominant colors in an image are identified using K-Means
clustering.

Color pairs are evaluated through color vision deficiency
simulation and perceptual color difference measurements
using CIEDE2000.

### 3. Apply Selective Correction

Only problematic colors are replaced using distinguishable
alternatives from the Okabe-Ito color palette.

Unaffected colors, including neutral colors such as black,
white, and gray, remain unchanged.

### 4. Validate the Result

The corrected image is evaluated again using color vision
deficiency simulation.

If problematic color combinations remain, the application
provides a warning instead of claiming complete correction.

### 5. Compare and Export

Users can compare the original and corrected images through
side-by-side and slider-based visual comparisons.

Corrected images can be exported in PNG format.

### 6. Optional AI Interpretation

Google Gemini can provide Turkish-language chart explanations,
identify visual elements, and extract chart values into
structured tables.

---

## Key Features

| Feature | Description |
| :--- | :--- |
| Selective Color Correction | Modifies conflicting colors rather than applying a global filter |
| Color Vision Simulation | Evaluates protanopia and deuteranopia |
| Machine Learning | Identifies dominant colors using K-Means clustering |
| Perceptual Color Analysis | Measures color differences with CIEDE2000 |
| AI-Powered Interpretation | Explains charts and educational graphics |
| Structured Data Extraction | Converts chart values into readable tables |
| Multi-Chart Analysis | Identifies and processes multiple charts within an image |
| Visual Comparison | Supports side-by-side and slider comparisons |
| PDF Processing | Supports multi-page educational documents |
| Local Color Processing | Core correction functionality operates without internet access |
| Audio Support | Reads generated explanations through browser speech functionality |
| Result Validation | Evaluates corrected colors through repeated simulation |

---

## System Architecture

```mermaid
flowchart TD
    A[Upload Image or PDF] --> B[Image Analysis]
    B --> C{Continuous Color Gradients?}

    C -->|Yes| D[Preserve Original and Display Warning]
    C -->|No| E[K-Means Color Clustering]

    E --> F[Color Vision Deficiency Simulation]
    F --> G[CIEDE2000 Color Difference Analysis]
    G --> H[Selective Color Correction]
    H --> I[Post-Correction Validation]

    I --> J[Visual Comparison]
    D --> J

    J --> K[Download Corrected Image]
    J -. Optional AI Request .-> L[Google Gemini]

    L --> M[Structured Response]
    M --> N[Chart Explanation]
    M --> O[Data Extraction]
    M --> P[Audio Explanation]
```

---

## Artificial Intelligence & Machine Learning

Spektra incorporates two distinct AI layers.

### Machine Learning Layer

The core color correction pipeline uses K-Means clustering
to identify dominant colors in uploaded materials.

This layer combines:

- K-Means clustering
- DaltonLens simulation
- CIEDE2000 perceptual color difference
- Okabe-Ito accessible color palette
- Post-correction validation

Color correction operates locally and does not require
an external AI service.

### Generative AI Layer

Google Gemini provides optional visual interpretation
and structured chart analysis.

Its responsibilities include:

- Explaining charts and diagrams
- Identifying chart elements
- Interpreting corrected colors
- Extracting numerical values
- Locating multiple charts within a page
- Producing structured responses through Pydantic schemas

Estimated values are explicitly marked so users can verify
them against the original material.

Mathematical observations derived from extracted data
are calculated programmatically rather than generated
directly by the language model.

### Model Training

Spektra does not train a custom foundation model.

K-Means clustering is performed independently on each image,
while Google Gemini is used as a pre-trained visual language model.

---

## Multi-Chart Analysis

Spektra supports educational pages containing multiple charts.

The AI layer identifies chart regions and processes each chart
separately to reduce the possibility of mixing data between charts.

Users can also manually select chart regions when automatic
detection is inaccurate.

<div align="center">

<img src="collab/reports/coklu-grafik.png" width="100%" alt="Multi-chart analysis">

*Multi-chart identification and structured data extraction.*

</div>

The original project documentation reports that all 23 values
in a four-chart demonstration page were extracted correctly.

This result represents a specific demonstration case and
should not be interpreted as a general accuracy benchmark.

---

## Technology Stack

### Backend & Machine Learning

| Technology | Purpose |
| :--- | :--- |
| Python 3.13 | Core application logic |
| FastAPI | Backend API |
| Scikit-learn | K-Means clustering |
| Scikit-image | Image processing and perceptual color analysis |
| DaltonLens | Color vision deficiency simulation |
| Pydantic | Structured AI responses |
| Google Gemini | Visual interpretation and data extraction |

### Frontend

| Technology | Purpose |
| :--- | :--- |
| React | Application interface |
| TypeScript | Type-safe frontend development |
| Vite | Frontend development and build system |
| Tailwind CSS | Interface styling |

### Development & Testing

| Technology | Purpose |
| :--- | :--- |
| Git | Version control |
| GitHub | Repository management and collaboration |
| Pytest | Automated testing |

---

## AI-Assisted Development

Spektra was developed through collaborative engineering
and AI-assisted software development workflows.

The team used AI development tools to support implementation,
technical exploration, debugging, and test generation.

Tools used during development included:

- Anthropic Claude Code
- OpenAI Codex
- Google Antigravity
- Google Gemini

These development tools are separate from the AI technologies
integrated into the application itself.

---

## Testing & Quality Assurance

The original project documentation reports a suite of
219 automated tests using pytest.

Claude Code and OpenAI Codex were used to generate
automated tests during development.

Test files cover areas including:

- Color detection
- Image processing
- Color correction
- Color vision deficiency simulation
- AI-powered interpretation
- Multi-chart processing
- Application interface functionality

The reported test count describes the documented
hackathon-stage test suite.

It does not represent an independently verified
test pass rate or code coverage percentage.

---

## Privacy & Data Handling

Spektra is designed to minimize unnecessary external
data transmission.

| Operation | Data Handling |
| :--- | :--- |
| Image Upload | Processed by the locally running application |
| Color Detection | Local processing |
| Color Correction | Local processing |
| Result Validation | Local processing |
| AI Interpretation | Sends image and relevant color information to Google Gemini when requested |
| Audio Playback | May use an external browser speech service depending on browser configuration |
| Uploaded Images | Not persistently stored by the application |
| AI Responses | May be cached locally in `.cache/` |

Core color correction functionality remains available
without Google Gemini.

External AI analysis is optional and is initiated
when the user requests it.

Users should avoid submitting sensitive or personally
identifiable information to external AI services.

---

## Sustainable Development Goals

Spektra was developed during the Gençlik 2053 Hackathon
under the theme of designing a sustainable future
through artificial intelligence.

The project aligns particularly with:

| Goal | Project Alignment |
| :--- | :--- |
| SDG 4 — Quality Education | Improving access to educational materials |
| SDG 10 — Reduced Inequalities | Reducing barriers for students with color vision deficiency |

By improving the accessibility of existing materials,
Spektra aims to support educational inclusion without
requiring educators to recreate or reprint resources.

---

## Repository Structure

```text
Spektra/
├── ArKhe/
│   ├── arayuz/
│   ├── tests/
│   ├── duzeltme.py
│   ├── goruntu.py
│   ├── simulasyon.py
│   ├── sunucu.py
│   ├── tespit.py
│   └── yapay_zeka.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
│
├── collab/
│   ├── reports/
│   ├── research/
│   ├── PROJE.md
│   ├── TASKS.md
│   └── PLAN.md
│
├── ornekler/
├── requirements.txt
├── README.md
└── README_TR.md
```

---

## Development

The frontend source code is located in the `frontend/`
directory.

The original project documentation specifies the following
frontend build workflow, tested with Node.js 22:

```bash
cd frontend
npm ci
npm run build
```

The build output is generated in the `ArKhe/arayuz/`
directory.

Additional project documentation:

- [Original Turkish Documentation](README_TR.md)
- [Project Documentation](collab/PROJE.md)
- [Development Tasks](collab/TASKS.md)
- [Development Plan](collab/PLAN.md)
- [Testing Guide](collab/TEST_REHBERI.md)

---

## Known Limitations

Spektra is a hackathon-stage engineering project
with known technical limitations.

- Currently focuses on red-green color vision deficiency,
  specifically protanopia and deuteranopia.
- Best suited to flat-color bar, line, and pie charts.
- Continuous color gradients and complex photographs
  are preserved rather than automatically recolored.
- Highly compressed JPEG images may produce
  less reliable color detection results.
- Existing text labels may still refer to original color names.
- External AI services may produce incorrect results.
- Multi-chart processing may be affected by API rate limits.
- Manual chart selection currently requires mouse
  or touchscreen interaction.

Important extracted values should always be checked
against the original educational material.

---

## Example Data

The `ornekler/` directory contains example educational
materials and demonstration charts.

The numerical values in these examples are synthetic
and do not represent real-world measurements.

---

## Project Team

Spektra was developed by Team ArKhe during the
Gençlik 2053 AI & Innovation Hackathon in December 2026.

### Original Hackathon Team

| Name | GitHub |
| :--- | :--- |
| Sarp Dindaroğlu — Team Captain | [@sarppd](https://github.com/sarppd) |
| Görkem Bayraktar | [@gorkmbayraktar](https://github.com/gorkmbayraktar) |
| Ömer Faruk Akpınar | [@omerfaruk-code](https://github.com/omerfaruk-code) |
| Eray Turnalı | — |

### Organization

Spektra is hosted under
[ArKheLab](https://github.com/ArKheLab),
a student-led engineering team exploring artificial
intelligence, software development, and research.

---

## License

No explicit software license has been added at this stage.

Public repository visibility does not constitute
permission for unrestricted redistribution or commercial use.

---

<div align="center">

<img src="https://github.com/ArKheLab.png" width="80" alt="ArKheLab Logo">

### Developed by Team ArKhe

**Engineering Intelligence. Building What's Next.**

[ArKheLab](https://github.com/ArKheLab)

*Building technology that leaves no one behind.*

2026 · Türkiye

</div>
