"""
seed_data.py — Populate Lex&Ledger with sample articles.
Run: python manage.py shell < seed_data.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'musimahq.settings')
django.setup()

from django.contrib.auth.models import User
from blog.models import Post, Pillar

# Create author
author, _ = User.objects.get_or_create(username='editor', defaults={
    'first_name': 'Lex&Ledger',
    'last_name': 'Editorial',
    'email': 'editor@lexledger.io',
    'is_staff': True,
})
author.set_password('editor123')
author.save()

ARTICLES = [
    {
        'pillar': Pillar.AI,
        'title': 'The EU AI Act: A Compliance Roadmap for General Counsel',
        'excerpt': 'The EU AI Act creates a tiered risk framework that fundamentally reshapes AI governance obligations. This guide walks legal teams through prohibited practices, high-risk system requirements, and the GPAI model obligations that take effect in August 2025.',
        'body': '''## Overview

The EU AI Act (Regulation 2024/1689) represents the world's first comprehensive horizontal legal framework for artificial intelligence. It entered into force on 1 August 2024, with a phased implementation timeline that culminates in full application by August 2026.

## Risk-Based Classification

The Act classifies AI systems into four tiers:

### Unacceptable Risk (Prohibited)
Certain practices are banned outright, including real-time biometric identification in public spaces (with narrow law-enforcement exceptions), social scoring systems, and manipulative subliminal techniques that exploit psychological vulnerabilities.

### High-Risk Systems
The most burdensome compliance obligations attach to AI systems listed in Annex III — covering critical infrastructure, employment decisions, education, law enforcement, migration control, and administration of justice. These systems must undergo conformity assessment, maintain technical documentation, implement human oversight measures, and register in the EU database.

### Limited Risk
Systems like chatbots face transparency obligations — users must be informed they are interacting with an AI.

### Minimal Risk
The vast majority of AI applications fall here and face no specific legal requirements under the Act.

## GPAI Model Obligations

The Act introduces novel obligations for General-Purpose AI (GPAI) models. All GPAI providers must maintain technical documentation and publish training data summaries. Models with "systemic risk" — determined by training compute exceeding 10^25 FLOPs — face additional adversarial testing and incident reporting requirements.

## Enforcement and Penalties

The Act establishes a European AI Office within the Commission and requires Member States to designate national competent authorities. Penalties for violations of prohibited practices reach **€35 million or 7% of global annual turnover**, whichever is higher.

## Action Points for Legal Teams

1. **Inventory** all AI systems in use or development
2. **Classify** each system under the Act's risk tiers
3. **Assess** whether any GPAI models used trigger Article 53 obligations
4. **Update** procurement contracts to require provider compliance documentation
5. **Establish** an AI governance committee with cross-functional membership

The GPAI obligations under Article 53 apply from **August 2025** — giving legal teams limited runway for compliance.
''',
        'is_featured': True,
        'tags': ['EU AI Act', 'AI Regulation', 'Compliance', 'GPAI', 'General Counsel'],
    },
    {
        'pillar': Pillar.FINTECH,
        'title': 'DORA Regulation: Operational Resilience Obligations for EU Financial Institutions',
        'excerpt': 'The Digital Operational Resilience Act (DORA) mandates comprehensive ICT risk management, incident reporting, and third-party oversight for financial entities operating in the EU. Compliance deadlines passed in January 2025 — here is where institutions stand.',
        'body': '''## What is DORA?

The Digital Operational Resilience Act (Regulation 2022/2554) is directly applicable across all EU Member States and covers a broad range of financial entities: banks, investment firms, payment institutions, crypto-asset service providers, insurance undertakings, and critical ICT third-party service providers.

## Core Obligations

### ICT Risk Management Framework
Article 6 requires entities to implement a comprehensive ICT risk management framework that addresses identification, protection, detection, response, and recovery from ICT-related incidents.

### Incident Reporting
Major ICT-related incidents must be reported to competent authorities using a standardised template. Initial notification is required within 4 hours of classification; an intermediate report within 72 hours; and a final report within one month.

### Digital Operational Resilience Testing
Entities must conduct regular testing of their ICT systems. Significant financial institutions (those meeting thresholds set by the ESAs) must additionally conduct Threat-Led Penetration Testing (TLPT) at least every three years.

### Third-Party Risk Management
DORA introduces a significant contractual requirements regime for ICT third-party service providers. Contracts must address audit rights, termination rights, service level agreements, and data location provisions.

### Critical ICT Third-Party Service Providers
The ESAs have powers to directly supervise providers designated as critical — a development that brings major cloud providers into direct regulatory scrutiny for the first time.

## Enforcement

DORA relies on existing national financial regulators for enforcement, which creates some divergence risk in application. Member States must apply effective, proportionate, and dissuasive penalties.
''',
        'is_featured': True,
        'tags': ['DORA', 'Fintech', 'Operational Resilience', 'EU', 'ICT Risk'],
    },
    {
        'pillar': Pillar.DATA,
        'title': 'GDPR Enforcement in 2025: A Statistical and Doctrinal Analysis',
        'excerpt': 'Five years after GDPR enforcement began in earnest, the enforcement landscape has clarified considerably. This analysis examines 2024-2025 DPA decisions, identifies the highest-risk processing activities, and extracts actionable guidance from the largest fines issued.',
        'body': '''## The Enforcement Landscape

As of Q1 2025, the GDPR enforcement database counts over 2,000 fines issued across EU/EEA jurisdictions. Total penalties exceed €4.5 billion, with Meta Platforms alone accounting for over €1.3 billion of that figure across five decisions.

## High-Risk Processing Categories

### Behavioural Advertising and Consent
The CJEU's *Maximize Social Media* line of cases and the Irish DPC's Meta decisions have established that tracking-based advertising requires freely given, specific, and informed consent. Legitimate interest cannot ground mass behavioural profiling.

### Employee Monitoring
DPA decisions in Spain, Germany, and France have drawn clear limits on employer monitoring of remote workers. Proportionality is the key inquiry — monitoring productivity through keystroke logging or continuous video capture systematically fails the test.

### AI and Automated Decision-Making
Article 22 GDPR prohibits decisions based solely on automated processing that produce legal or similarly significant effects. The expansion of AI-driven hiring, credit scoring, and fraud detection has brought Article 22 into focus — with German and Italian DPAs issuing notable guidance.

## Largest Fines (2024)

| Organisation | DPA | Fine | Basis |
|---|---|---|---|
| Meta | Irish DPC | €91M | Password storage |
| LinkedIn | Irish DPC | €310M | Consent/LI for advertising |
| Uber | Dutch AP | €290M | SCCs for US transfers |

## Compliance Priorities

The enforcement record points clearly to three priorities:
1. Consent architecture for digital advertising
2. Data transfer mechanisms following Schrems II
3. Article 22-compliant documentation for automated decision systems
''',
        'is_featured': False,
        'tags': ['GDPR', 'Data Protection', 'DPA', 'Enforcement', 'Privacy'],
    },
    {
        'pillar': Pillar.STARTUP,
        'title': 'SAFEs vs. Convertible Notes in 2025: A Founder and Investor Legal Guide',
        'excerpt': 'The post-SVB rate environment has shifted the economics of startup financing instruments. This guide compares YC\'s SAFE, MFN provisions, convertible notes, and the emerging ASA framework — covering tax treatment, cap table management, and investor protection clauses.',
        'body': '''## The Instruments

### Simple Agreement for Future Equity (SAFE)
Introduced by Y Combinator in 2013 and revised in 2018, the post-money SAFE is now the dominant early-stage instrument in Silicon Valley and increasingly internationally. It is not a debt instrument — no interest accrues, no maturity date triggers a repayment obligation.

**Key terms:**
- Valuation cap (or uncapped)
- Discount rate (typically 10-20%)
- MFN provision
- Pro-rata rights (optional)

### Convertible Notes
Unlike SAFEs, convertible notes are debt instruments. They carry an interest rate (typically 5-8%), a maturity date (12-24 months), and convert to equity upon a qualifying financing round.

**The post-SVB shift:** Rising interest rates made the interest accrual on convertible notes more economically significant — pushing many founders toward SAFEs despite investors' historical preference for the debt-instrument protections convertible notes provide.

## Tax Analysis

### US Treatment
Under US tax law, SAFE instruments are treated as equity for most purposes, avoiding the interest income recognition that convertible notes generate annually. This has significant implications for foreign investors in US startups and for founders considering early-stage buybacks.

### UK ASA
The Advanced Subscription Agreement (ASA) is the UK equivalent, recognised by HMRC as eligible for EIS/SEIS relief — a significant advantage for UK-based angel investors unavailable with US-origin instruments.

## Investor Protections and Negotiating Dynamics

**Most Favoured Nation (MFN):** The MFN clause in a SAFE requires the company to offer a subsequent SAFE investor's better terms to prior SAFE holders. Founders should track the MFN chain carefully — a round of SAFEs on aggressive terms can retroactively reprice earlier instruments.

**Pro-Rata Rights:** The right to participate in future rounds to maintain ownership percentage. Investors increasingly demand this as a SAFE term, though YC's standard SAFE form makes it optional.

## Cap Table Modelling

The post-money SAFE calculates dilution from a known post-money valuation cap, making cap table management more predictable than pre-money SAFEs. Founders should model conversion scenarios across multiple SAFE tranches before each round.
''',
        'is_featured': True,
        'tags': ['SAFE', 'Convertible Note', 'Startup', 'Venture Capital', 'Founder'],
    },
    {
        'pillar': Pillar.AI,
        'title': 'AI Liability in the EU: Product Liability Directive Reform and the AI Liability Directive',
        'excerpt': 'The EU\'s parallel reform of product liability law and introduction of a dedicated AI Liability Directive will reshape how victims of AI-caused harm pursue compensation — and how companies structure their AI risk management.',
        'body': '''## Two Parallel Instruments

The European Commission has pursued a dual-track approach to AI civil liability:

1. **Revised Product Liability Directive (PLD)** — extending product liability to software and digital services
2. **AI Liability Directive (AILD)** — creating a targeted disclosure and fault-based liability regime

## The Revised Product Liability Directive

The revised PLD, agreed in 2024, makes software — including AI systems — "products" for liability purposes. The key changes:

- **Development risk defence** narrowed for AI systems
- **Burden of proof** shifts to defendants for non-disclosure of evidence
- **Damage** concept expanded to include medically recognised psychological harm and data corruption

## The AI Liability Directive

The AILD addresses fault-based claims — primarily negligence — where a claimant suffers harm from an AI system. Its central mechanism is the **presumption of causal link**: where a defendant has breached an AI Act obligation *and* it is plausible that the breach caused the damage, causation is presumed.

For high-risk AI systems (as defined by the AI Act), the presumption applies automatically. For other systems, courts must assess plausibility.

### Disclosure of Evidence
Before the presumption applies, claimants must request disclosure of relevant documentation from the AI system's operator. Courts can order such disclosure, and unexplained non-compliance triggers an adverse inference.

## Implications for Practitioners

**Insurance:** The combination of expanded PLD scope and AILD presumptions significantly increases the insurable risk profile of AI deployments. Legal teams should engage risk management teams early.

**Contractual allocation:** Supply chain contracts for AI components will need to address liability pass-through, indemnification, and compliance warranty provisions.

**Documentation:** Maintaining comprehensive audit trails of AI system decisions — already required by the AI Act — is now essential to defending civil claims.
''',
        'is_featured': False,
        'tags': ['AI Liability', 'EU', 'Product Liability', 'AI Act', 'Civil Law'],
    },
    {
        'pillar': Pillar.DATA,
        'title': 'Cross-Border Data Transfers After Schrems: SCCs, TIAs, and the US Data Privacy Framework',
        'excerpt': 'The EU-US Data Privacy Framework adopted in 2023 provides a third adequacy mechanism for transatlantic data transfers, but its legal durability remains contested. This guide covers SCC implementation, Transfer Impact Assessments, and practical compliance strategy.',
        'body': '''## The Post-Schrems Transfer Landscape

Two CJEU rulings — *Schrems I* (2015) and *Schrems II* (2020) — invalidated the Safe Harbour and Privacy Shield arrangements for transatlantic data transfers, forcing a generation of compliance teams to rebuild their transfer architecture on alternative foundations.

## Current Transfer Mechanisms

### EU-US Data Privacy Framework (DPF)
The DPF, adopted by adequacy decision in July 2023, provides a streamlined transfer basis for transfers to DPF-certified US organisations. Max Schrems' organisation NOYB has already filed complaints, and the legal community broadly anticipates *Schrems III* — though timing is uncertain.

**Practical implication:** Organisations relying exclusively on the DPF face certification, monitoring, and potential invalidation risk. Layering SCCs onto DPF transfers remains prudent.

### Standard Contractual Clauses (2021)
The 2021 SCCs replaced the earlier 2010 versions and introduced a modular structure covering controller-to-controller, controller-to-processor, processor-to-controller, and processor-to-processor transfers.

**Transfer Impact Assessments (TIAs):** Schrems II requires a case-by-case assessment of the legal framework in the destination country. For US transfers, the TIA must address Executive Order 14086 and the redress mechanism it establishes.

### Binding Corporate Rules (BCRs)
BCRs remain the gold standard for intra-group transfers but require DPA approval — a multi-year process that limits their practical utility for smaller organisations or urgent transfer needs.

## Building a Defensible Transfer Architecture

A resilient transfer programme combines:

1. **DPF certification** (for US transfers) as primary mechanism
2. **Supplementary SCCs** as contractual backstop
3. **TIA documentation** for high-volume or high-sensitivity transfers
4. **Data minimisation** to limit transfer volume and exposure
5. **Localisation** where business case supports infrastructure investment

The EDPB's Recommendations 01/2020 remain the authoritative guidance on TIA methodology.
''',
        'is_featured': False,
        'tags': ['GDPR', 'Data Transfers', 'SCCs', 'Privacy Shield', 'Schrems'],
    },
    {
        'pillar': Pillar.FINTECH,
        'title': 'Crypto Asset Regulation: MiCA Implementation and What It Means for Token Issuers',
        'excerpt': 'The Markets in Crypto-Assets Regulation (MiCA) is now directly applicable across the EU, creating the world\'s most comprehensive legal framework for digital assets. This analysis covers the three token categories, white paper obligations, and the CASP licensing regime.',
        'body': '''## MiCA in Force

Regulation 2023/1114 on Markets in Crypto-Assets (MiCA) entered into force in June 2023. Title III and IV (e-money tokens and asset-referenced tokens) applied from 30 June 2024; Title V (crypto-asset service providers) from 30 December 2024.

## Three Asset Categories

MiCA distinguishes three categories of crypto-asset:

### Asset-Referenced Tokens (ARTs)
ARTs maintain stable value by referencing multiple currencies, commodities, or other crypto-assets. Issuers must obtain authorisation from their home Member State NCA and maintain a reserve of assets. 'Significant' ARTs face additional ECB oversight.

### E-Money Tokens (EMTs)
EMTs reference a single official currency and function as electronic money. Issuers must be authorised as credit institutions or e-money institutions — effectively meaning EMTs are issued by regulated entities only.

### Other Crypto-Assets (including utility tokens)
Non-ART, non-EMT crypto-assets fall here. Issuers must publish a white paper meeting detailed content requirements but generally need not seek prior authorisation (unless public offering thresholds apply).

## White Paper Requirements

Article 6 specifies mandatory white paper content including: issuer information, project description, rights attached, technology description, risk factors, and environmental sustainability disclosures. White papers must be filed with the NCA at least 20 working days before publication.

## CASP Licensing

Entities providing crypto-asset services — exchange, custody, portfolio management, advice — must be authorised as CASPs. The regime is passportable across the EU.

**Transition:** Entities providing services before MiCA's application date benefited from an 18-month transitional period, expiring June 2026.

## NFTs

MiCA largely exempts unique, non-fungible NFTs. However, the Commission's guidance makes clear that "NFT" labelling is not determinative — economic substance governs classification, and fractionalized or fungible NFTs may fall within scope.
''',
        'is_featured': True,
        'tags': ['MiCA', 'Crypto', 'Blockchain', 'Token', 'EU Regulation', 'DeFi'],
    },
    {
        'pillar': Pillar.STARTUP,
        'title': 'AI-Powered Legal Research: Professional Responsibility Framework for Law Firms',
        'excerpt': 'As large language models become embedded in legal workflows, bar association guidance on AI competence is crystallising. This analysis synthesises ABA, SRA, and Law Society guidance to build a firm-level AI governance framework consistent with professional responsibility obligations.',
        'body': '''## The Competence Question

Professional competence obligations — ABA Model Rule 1.1, SRA Principle 4 — require lawyers to maintain competence in the tools they deploy. Comment 8 to Rule 1.1 specifically notes that "a lawyer should keep abreast of changes in the law and its practice, including the benefits and risks associated with relevant technology."

AI legal research tools introduce new dimensions of competence risk:

- **Hallucination:** LLMs can generate plausible-sounding but fabricated case citations. *Mata v. Avianca* and subsequent sanctions orders underscore that citing AI-generated phantom cases is sanctionable.
- **Jurisdictional gaps:** Training data cutoffs and geographic coverage limitations create risk of missing controlling authority.
- **Confidentiality:** Inputting client information into commercial AI systems may constitute a disclosure depending on privacy policies and data retention practices.

## Supervisory Obligations

Under Rule 5.1 (partners and supervisory lawyers) and Rule 5.3 (supervision of non-lawyers), senior lawyers bear responsibility for establishing systems to ensure AI use by associates and staff complies with professional obligations.

A defensible AI governance framework includes:

1. **Approved tool list** — only platforms with reviewed privacy policies and enterprise data agreements
2. **Mandatory verification** — AI-generated research must be independently verified against primary sources
3. **Citation protocol** — all cited materials must be reviewed in full before filing
4. **Training** — mandatory training on AI limitations before unsupervised use
5. **Documentation** — maintain records of AI use for matter files

## Billing and Fee Transparency

Emerging bar guidance suggests AI efficiency gains should be passed to clients through reduced hours billed, not captured as profit. ABA Formal Opinion 512 addresses this directly — AI-generated work product should not be billed at the same rate as attorney time if AI substantially reduced the time required.

## The Path Forward

Firms that establish clear AI governance frameworks now will be better positioned as bar association guidance continues to develop. The firms most at risk are those deploying AI tools without formal supervision structures.
''',
        'is_featured': False,
        'tags': ['Legal Tech', 'AI', 'Professional Responsibility', 'Law Firm', 'ABA'],
    },
]

Post.objects.filter(author=author).delete()

for art in ARTICLES:
    tags = art.pop('tags', [])
    post = Post.objects.create(
        author=author,
        status=Post.Status.PUBLISHED,
        **art
    )
    if tags:
        post.tags.set(tags)
    print(f"  ✓ Created: {post.title[:60]}")

print(f"\nSeeded {len(ARTICLES)} articles for Lex&Ledger.")
