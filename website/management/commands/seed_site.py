"""
Seed the MarkSense website with launch-ready content.

Usage:
    python manage.py seed_site
    python manage.py seed_site --reset        # replace all website content
    python manage.py seed_site --no-user      # do not create the demo admin

The content is intentionally editable in the Content Studio at /admin/.
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from website.models import (
    AboutPage,
    ApproachStep,
    Faq,
    HeroSection,
    Industry,
    Milestone,
    PageHeader,
    Service,
    SiteSettings,
    Solution,
    SolutionCategory,
    Stat,
    TeamRole,
    Value,
)

HERO_IMAGE = "hero/hero-main.jpg"
ABOUT_IMAGE = "about/about-team.jpg"

CATEGORY_IMAGES = {
    "energy-management": "categories/energy.jpg",
    "infrastructure-management": "categories/infrastructure.jpg",
    "pipeline-integrity": "categories/pipelines.jpg",
    "premise-security": "categories/security.jpg",
    "telecom-intelligence": "categories/telecom.jpg",
    "future-solutions": "categories/future.jpg",
}

SOLUTION_IMAGES = {
    "markvision": "solutions/markvision.jpg",
    "marktwin": "solutions/marktwin.jpg",
    "markshield": "solutions/markshield.jpg",
    "dcvg-cips-survey": "solutions/dcvg.jpg",
    "interactive-pipeline-mapping": "solutions/mapping.jpg",
    "wall-thickness-mapping": "solutions/wall-thickness.jpg",
    "3d-weld-connection-analysis": "solutions/weld.jpg",
    "real-time-cp-monitoring": "solutions/cp.jpg",
    "markdroneguard": "solutions/droneguard.jpg",
    "markguard": "solutions/markguard.jpg",
    "network-performance-monitoring": "solutions/network.jpg",
    "regulatory-compliance-spectrum": "solutions/spectrum.jpg",
    "cross-border-interference-monitoring": "solutions/crossborder.jpg",
    "private-lte-5g-design": "solutions/private5g.jpg",
    "smartairsense": "solutions/future.jpg",
    "tracksense": "solutions/future.jpg",
    "thunderalert": "solutions/future.jpg",
    "smartboilermonitor": "solutions/future.jpg",
    "pumptwin": "solutions/future.jpg",
}

CATEGORIES = [
    {
        "name": "Energy Management",
        "slug": "energy-management",
        "tagline": "Know every kilowatt. Cut every waste.",
        "description": (
            "Make energy a measurable, manageable part of operations. We connect "
            "meters, substations and production data into one live view of consumption, "
            "cost and carbon — then surface the savings that matter."
        ),
        "icon": "bi-lightning-charge",
        "order": 1,
    },
    {
        "name": "Infrastructure & Predictive Maintenance",
        "slug": "infrastructure-management",
        "tagline": "Move from reacting to predicting.",
        "description": (
            "Digital twins and AI condition monitoring give your engineering teams a "
            "living model of every critical asset, with early warning of the failures "
            "that would otherwise arrive unannounced."
        ),
        "icon": "bi-buildings",
        "order": 2,
    },
    {
        "name": "Pipeline Integrity",
        "slug": "pipeline-integrity",
        "tagline": "Every metre, every joint, under control.",
        "description": (
            "Assess cathodic protection, map coating defects, track wall loss and "
            "monitor remote pipeline conditions continuously — so integrity decisions "
            "are based on evidence, not intervals."
        ),
        "icon": "bi-water",
        "order": 3,
    },
    {
        "name": "Premise Security & Monitoring",
        "slug": "premise-security",
        "tagline": "A perimeter that thinks for itself.",
        "description": (
            "Fuse computer vision, drone detection and access intelligence into one "
            "security picture. MarkSense helps teams detect threats earlier, verify "
            "faster and respond with the right resources."
        ),
        "icon": "bi-shield-check",
        "order": 4,
    },
    {
        "name": "Telecom Intelligence",
        "slug": "telecom-intelligence",
        "tagline": "Clarity across every frequency.",
        "description": (
            "Monitor network performance, spectrum occupancy and cross-border "
            "interference, and design private LTE/5G networks built for the realities "
            "of industrial sites."
        ),
        "icon": "bi-broadcast",
        "order": 5,
    },
    {
        "name": "Future Solutions",
        "slug": "future-solutions",
        "tagline": "What we are building next.",
        "description": (
            "Our roadmap follows the field. These emerging products extend the "
            "MarkSense sensing platform into air quality, mobile assets, severe weather, "
            "thermal systems and rotating equipment."
        ),
        "icon": "bi-stars",
        "order": 6,
        "is_future": True,
    },
]

SOLUTIONS = [
    # ------------------------------------------------------------------ energy
    {
        "category": "energy-management",
        "name": "MarkVision",
        "slug": "markvision",
        "tagline": "Industrial energy intelligence, in real time.",
        "summary": (
            "An industrial energy management system that turns meters, sensors and "
            "production data into a live picture of energy performance — and the savings "
            "hiding inside it."
        ),
        "description": (
            "MarkVision connects your utility meters, sub-metering, substations and "
            "production systems into a single, production-normalised view of energy use. "
            "Operators see what is consuming power right now; engineers see where "
            "performance is drifting; leadership sees cost and carbon in the same frame.\n\n"
            "Purpose-built for industrial environments, MarkVision works across "
            "electricity, gas, steam, compressed air and water. Automated measurement "
            "and verification (M&V) closes the loop on efficiency projects, while "
            "anomaly detection flags leaks, idle loads and failing equipment before they "
            "show up on the bill.\n\n"
            "Deploy on-site, in your private cloud or as a managed service. MarkVision "
            "is designed to integrate with the SCADA, historians and ERP systems you "
            "already run."
        ),
        "features": (
            "Real-time energy monitoring across lines, utilities and substations\n"
            "Automated measurement & verification and ISO 50001-ready reporting\n"
            "Load profiling, demand forecasting and tariff optimisation\n"
            "Anomaly detection for leaks, idle loads and inefficient equipment\n"
            "Production-normalised KPIs such as kWh per unit\n"
            "Role-based dashboards for operators, engineers and executives"
        ),
        "outcomes": (
            "Lower energy spend without compromising output\n"
            "Faster identification of waste and performance drift\n"
            "Audit-ready sustainability and efficiency reporting"
        ),
        "icon": "bi-speedometer2",
        "status": "live",
        "is_featured": True,
        "order": 1,
    },
    # ---------------------------------------------------- infrastructure / twins
    {
        "category": "infrastructure-management",
        "name": "MarkTwin",
        "slug": "marktwin",
        "tagline": "A living digital replica of your physical asset.",
        "summary": (
            "MarkTwin builds a continuously updated digital twin of your plant, network "
            "or facility — connecting 3D geometry to live sensor data and maintenance "
            "history."
        ),
        "description": (
            "A digital twin is only useful when it stays true to the asset. MarkTwin "
            "binds your 3D models and engineering drawings to real-time sensor streams, "
            "inspection records and work history, creating a single operational replica "
            "that evolves with the physical world.\n\n"
            "Engineering teams use MarkTwin to visualise condition, test maintenance "
            "scenarios and brief field crews before they arrive on site. Operations "
            "teams use it to locate alarms instantly, understand dependencies and make "
            "faster, safer decisions.\n\n"
            "MarkTwin is vendor-neutral and integrates with common BIM, CAD, GIS and "
            "historian platforms, so your existing engineering data keeps working."
        ),
        "features": (
            "3D visualisation of assets, systems and spatial relationships\n"
            "Live binding of sensor, alarm and maintenance data to the model\n"
            "Scenario simulation for maintenance and outage planning\n"
            "Complete condition and intervention history per asset\n"
            "Integration with BIM, CAD, GIS, historians and CMMS\n"
            "Web and mobile access for office and field teams"
        ),
        "outcomes": (
            "A single operational view of complex assets\n"
            "Shorter planning cycles and safer field execution\n"
            "Better decisions from connected engineering data"
        ),
        "icon": "bi-boxes",
        "status": "live",
        "is_featured": True,
        "order": 1,
    },
    {
        "category": "infrastructure-management",
        "name": "MarkShield",
        "slug": "markshield",
        "tagline": "Predict failures before they become outages.",
        "summary": (
            "Real-time condition monitoring with AI-based predictive maintenance for "
            "rotating equipment, electrical assets and critical machinery."
        ),
        "description": (
            "MarkShield listens to your assets. Vibration, temperature, acoustic, oil and "
            "electrical signatures are collected continuously and compared against "
            "learned baselines for each machine — not generic thresholds.\n\n"
            "When behaviour starts to drift, MarkShield raises a prioritised alert with "
            "the evidence attached: the trend, the likely failure mode and the remaining "
            "useful life estimate. Maintenance teams can plan the intervention instead of "
            "responding to a breakdown.\n\n"
            "The platform supports motors, pumps, compressors, gearboxes, transformers "
            "and more, and connects to your CMMS to turn predictions into work orders."
        ),
        "features": (
            "Continuous vibration, temperature, acoustic and electrical monitoring\n"
            "AI anomaly detection with asset-specific baselines\n"
            "Remaining useful life estimates and failure-mode classification\n"
            "Prioritised alerts with evidence and recommended actions\n"
            "CMMS and work-order integration\n"
            "Fleet-wide health dashboards and reliability reporting"
        ),
        "outcomes": (
            "Fewer unplanned outages and emergency repairs\n"
            "Maintenance planned around actual condition\n"
            "Longer asset life and lower total cost of ownership"
        ),
        "icon": "bi-shield-plus",
        "status": "live",
        "order": 2,
    },
    # --------------------------------------------------------------- pipelines
    {
        "category": "pipeline-integrity",
        "name": "DCVG & CIPS Survey",
        "slug": "dcvg-cips-survey",
        "tagline": "Field-tested insight into cathodic protection performance.",
        "summary": (
            "Direct Current Voltage Gradient and Close Interval Potential surveys that "
            "assess the real effectiveness of your cathodic protection system and locate "
            "coating defects."
        ),
        "description": (
            "A cathodic protection system is only as good as its weakest point. Our DCVG "
            "and CIPS surveys combine field measurement with structured analysis to show "
            "where protection is working, where coating has failed and where interference "
            "is compromising the pipeline.\n\n"
            "Crews capture close-interval pipe-to-soil potentials and voltage gradients "
            "along the route. MarkSense analysts reconcile the data with route maps, "
            "rectifier readings and coating history to produce a prioritised, "
            "GIS-ready integrity picture.\n\n"
            "The result is a defensible assessment of CP effectiveness, a clear dig list "
            "and a remediation plan your integrity team can act on."
        ),
        "features": (
            "DCVG coating-defect surveys with severity classification\n"
            "CIPS and DCVG combined survey campaigns\n"
            "CP effectiveness scoring along the full route\n"
            "Rectifier, anode and interference diagnostics\n"
            "GIS-ready defect maps and alignment-sheet overlays\n"
            "Prioritised excavation and remediation recommendations"
        ),
        "outcomes": (
            "Evidence-based CP effectiveness assessment\n"
            "Targeted digs instead of blanket excavation\n"
            "A clear, auditable integrity record"
        ),
        "icon": "bi-geo-alt",
        "status": "live",
        "order": 1,
    },
    {
        "category": "pipeline-integrity",
        "name": "Interactive Pipeline Mapping",
        "slug": "interactive-pipeline-mapping",
        "tagline": "See every metre of your pipeline network.",
        "summary": (
            "A web-based GIS view of your pipeline network, combining alignment, "
            "inspection, integrity and field data in one interactive map."
        ),
        "description": (
            "Pipeline data usually lives in too many places: alignment sheets, spreadsheets, "
            "inspection reports and field notes. Interactive Pipeline Mapping brings it "
            "together in a single web map that everyone can read.\n\n"
            "Move along the route to see coating condition, wall thickness, CP readings, "
            "crossings, risk scores and inspection history at each location. Field teams "
            "can update observations from mobile devices; office teams see changes "
            "immediately.\n\n"
            "Layers are configurable, so the map works for integrity engineers, "
            "operations, regulators and management without duplicating data."
        ),
        "features": (
            "Web GIS with route, asset and inspection layers\n"
            "Alignment-sheet and kilometre-point navigation\n"
            "Risk heatmaps and integrity hotspot views\n"
            "Mobile field data capture with offline support\n"
            "Role-based access and shareable views\n"
            "Export to standard GIS and reporting formats"
        ),
        "outcomes": (
            "One authoritative pipeline map\n"
            "Faster integrity reviews and regulatory responses\n"
            "Better coordination between field and office"
        ),
        "icon": "bi-map",
        "status": "live",
        "order": 2,
    },
    {
        "category": "pipeline-integrity",
        "name": "Wall-Thickness Mapping",
        "slug": "wall-thickness-mapping",
        "tagline": "Know where your pipe is thinning — before it fails.",
        "summary": (
            "Turn inspection and UT data into a wall-thickness map of coated and insulated "
            "pipe, with corrosion trends and risk-ranked dig locations."
        ),
        "description": (
            "Wall-thickness data is only valuable when it is spatial. Our mapping service "
            "ingests ultrasonic, inline inspection and field measurement data and renders "
            "it against the pipeline route, including coated and insulated sections where "
            "external corrosion is easy to miss.\n\n"
            "MarkSense calculates corrosion rates, highlights anomalous readings and "
            "ranks locations by remaining life and consequence. Integrity teams get a "
            "defensible dig list rather than a spreadsheet of readings.\n\n"
            "The map updates as new inspections arrive, so the picture improves over time."
        ),
        "features": (
            "Wall-thickness heatmaps along the pipeline route\n"
            "Corrosion-rate calculation and trend analysis\n"
            "Coverage for coated and insulated pipe sections\n"
            "Anomaly flagging and remaining-life estimates\n"
            "Risk-ranked dig-list generation\n"
            "Integration with ILI, UT and field inspection data"
        ),
        "outcomes": (
            "Maintenance focused on the highest-risk locations\n"
            "Earlier detection of external corrosion\n"
            "Clear evidence for repair and replacement decisions"
        ),
        "icon": "bi-layers",
        "status": "live",
        "order": 3,
    },
    {
        "category": "pipeline-integrity",
        "name": "3D Weld & Connection Analysis",
        "slug": "3d-weld-connection-analysis",
        "tagline": "A closer look at the joints that matter most.",
        "summary": (
            "3D model-based inspection and cracking analysis at welds, nozzles and "
            "connections, with repeatable comparison across inspection campaigns."
        ),
        "description": (
            "Welds, nozzles and connections concentrate stress and are difficult to "
            "inspect consistently. We build high-resolution 3D models of these locations "
            "from scan and inspection data, then analyse them for cracking, distortion and "
            "geometry change.\n\n"
            "Because each inspection is aligned to the same model, small changes become "
            "visible. Engineers can compare campaigns side by side, track crack growth and "
            "plan repairs with a clear understanding of the joint's condition.\n\n"
            "Findings are delivered as annotated 3D models and concise reports that "
            "connect directly to your integrity management process."
        ),
        "features": (
            "3D modelling of welds, nozzles and connection details\n"
            "Crack detection and geometry-change analysis\n"
            "Inspection-to-inspection comparison and growth tracking\n"
            "Annotated 3D findings linked to asset tags\n"
            "Support for fitness-for-service assessment\n"
            "Clear reporting for engineering and regulatory review"
        ),
        "outcomes": (
            "Earlier detection of weld and connection defects\n"
            "Confident repair and replacement planning\n"
            "A repeatable record of joint condition over time"
        ),
        "icon": "bi-badge-3d",
        "status": "live",
        "order": 4,
    },
    {
        "category": "pipeline-integrity",
        "name": "Real-Time CP Monitoring",
        "slug": "real-time-cp-monitoring",
        "tagline": "Continuous cathodic protection visibility, from anywhere.",
        "summary": (
            "Remote monitoring units and a live dashboard that keep cathodic protection "
            "performance visible between surveys — with instant alerts when protection "
            "is lost."
        ),
        "description": (
            "Periodic surveys leave long gaps. Real-Time CP Monitoring closes them with "
            "rugged remote monitoring units that report pipe-to-soil potential, "
            "rectifier output and test-post readings continuously.\n\n"
            "The dashboard shows protection status across the network, trends over time "
            "and alerts when readings move outside safe limits. Interference events, "
            "rectifier failures and anode depletion are visible immediately rather than "
            "at the next survey.\n\n"
            "Units can be solar-powered for off-grid locations and communicate over "
            "cellular or satellite links."
        ),
        "features": (
            "Remote monitoring units for test posts and rectifiers\n"
            "Continuous pipe-to-soil potential and TRU readings\n"
            "Instant alerts for protection loss and interference\n"
            "Network-wide CP status dashboard and trend history\n"
            "Solar and battery options for off-grid sites\n"
            "Cellular or satellite communications"
        ),
        "outcomes": (
            "Protection gaps detected in hours, not months\n"
            "Fewer field visits and lower survey costs\n"
            "Continuous evidence for integrity compliance"
        ),
        "icon": "bi-battery-charging",
        "status": "live",
        "order": 5,
    },
    # ---------------------------------------------------------------- security
    {
        "category": "premise-security",
        "name": "MarkDroneGuard",
        "slug": "markdroneguard",
        "tagline": "Detect, classify and counter unauthorised drones.",
        "summary": (
            "A layered counter-drone system that detects, identifies and — where legally "
            "permitted — mitigates unauthorised drone activity over sensitive sites."
        ),
        "description": (
            "Drones are now a routine security concern for critical sites. MarkDroneGuard "
            "combines RF detection, radar and electro-optical sensing to find aerial "
            "intrusions early, classify the threat and give security teams time to respond.\n\n"
            "The system distinguishes common drone models from birds and other objects, "
            "tracks flight paths and alerts operators through a unified map. Mitigation "
            "options, including jamming, are deployed only where local regulation permits "
            "and with appropriate controls.\n\n"
            "MarkDroneGuard integrates with existing VMS and command-centre platforms, so "
            "drone alerts appear alongside the rest of your security picture."
        ),
        "features": (
            "RF spectrum detection and drone signature classification\n"
            "Radar and electro-optical sensor fusion\n"
            "Live track map with operator alerts and recording\n"
            "Regulation-aware mitigation and jamming options\n"
            "Integration with VMS and command-centre platforms\n"
            "Day/night operation for fixed and mobile deployments"
        ),
        "outcomes": (
            "Earlier warning of aerial intrusions\n"
            "Faster, better-informed security response\n"
            "Layered protection for high-value sites"
        ),
        "icon": "bi-airplane",
        "status": "live",
        "order": 1,
    },
    {
        "category": "premise-security",
        "name": "MarkGuard",
        "slug": "markguard",
        "tagline": "AI perimeter security that never blinks.",
        "summary": (
            "AI-based perimeter security and intrusion detection, combined with gate, "
            "vehicle, visitor and crowd intelligence in one operational view."
        ),
        "description": (
            "MarkGuard turns existing cameras into an intelligent security layer. Computer "
            "vision detects perimeter intrusion, loitering, unusual movement and safety "
            "events in real time, filtering out the noise that makes operators ignore "
            "alerts.\n\n"
            "Beyond the fence, MarkGuard brings gate activity into the same picture: "
            "people counting, guest entry, vehicle detection and access control, plus crowd "
            "control and emergency detection. Security and operations teams share one "
            "timeline of what happened and when.\n\n"
            "The platform works with a wide range of IP cameras and can run at the edge, "
            "on-premise or in the cloud."
        ),
        "features": (
            "AI video analytics with virtual fencing and intrusion detection\n"
            "Gate monitoring and people counting\n"
            "Guest entry management and visitor logs\n"
            "Vehicle detection and access control\n"
            "Crowd control and emergency detection\n"
            "Unified alert timeline with VMS and access-control integration"
        ),
        "outcomes": (
            "Fewer false alarms and more attention on real threats\n"
            "A single view of perimeter, gate and crowd activity\n"
            "Faster incident review and reporting"
        ),
        "icon": "bi-camera-video",
        "status": "live",
        "is_featured": True,
        "order": 2,
    },
    # ----------------------------------------------------------------- telecom
    {
        "category": "telecom-intelligence",
        "name": "Network Performance Monitoring",
        "slug": "network-performance-monitoring",
        "tagline": "End-to-end visibility across radio and transport.",
        "summary": (
            "Continuous monitoring of network performance across RAN, transport and core, "
            "with anomaly detection and service-quality insight."
        ),
        "description": (
            "Network problems rarely announce themselves. MarkSense monitors performance "
            "across radio, transport and core networks, correlating KPIs, alarms and "
            "service quality into a single operational view.\n\n"
            "AI models establish normal behaviour for each cell and link, then flag "
            "degradation before customers feel it. Engineers get the likely cause and the "
            "affected services, not just another threshold alarm.\n\n"
            "Dashboards can be tailored for NOC teams, regional managers and executives, "
            "with scheduled reports for regulators and partners."
        ),
        "features": (
            "RAN, transport and core KPI monitoring\n"
            "AI-driven anomaly detection and root-cause hints\n"
            "Service-quality and customer-impact scoring\n"
            "Cell and link health dashboards\n"
            "NOC alerting and ticketing integration\n"
            "Scheduled operational and regulatory reporting"
        ),
        "outcomes": (
            "Problems found before customers report them\n"
            "Shorter mean time to repair\n"
            "Clear performance evidence for partners and regulators"
        ),
        "icon": "bi-graph-up-arrow",
        "status": "live",
        "order": 1,
    },
    {
        "category": "telecom-intelligence",
        "name": "Regulatory Compliance & Spectrum Occupancy",
        "slug": "regulatory-compliance-spectrum",
        "tagline": "Prove compliance. Understand your spectrum.",
        "summary": (
            "Spectrum occupancy measurement and compliance reporting that shows regulators "
            "and operators exactly how frequencies are being used."
        ),
        "description": (
            "Spectrum is a shared, regulated resource. Our monitoring systems measure "
            "occupancy over time and geography, document authorised and unauthorised use, "
            "and produce the evidence regulators require.\n\n"
            "Operators use the same data to plan capacity, validate coverage claims and "
            "investigate interference. Reports are generated automatically against "
            "licence conditions, with clear maps and trend analysis.\n\n"
            "Fixed and mobile monitoring configurations are available for national, "
            "regional and site-level programmes."
        ),
        "features": (
            "Wideband spectrum occupancy measurement\n"
            "Licence-condition compliance reporting\n"
            "Authorised vs. unauthorised transmitter detection\n"
            "Geographic occupancy maps and trend analysis\n"
            "Automated regulatory report generation\n"
            "Fixed and mobile monitoring configurations"
        ),
        "outcomes": (
            "Defensible compliance evidence\n"
            "Better spectrum planning and utilisation\n"
            "Faster resolution of interference cases"
        ),
        "icon": "bi-radioactive",
        "status": "live",
        "order": 2,
    },
    {
        "category": "telecom-intelligence",
        "name": "Cross-Border Interference Monitoring",
        "slug": "cross-border-interference-monitoring",
        "tagline": "Find and resolve interference across borders.",
        "summary": (
            "Coordinated monitoring that detects, locates and characterises interference "
            "crossing national or regional boundaries."
        ),
        "description": (
            "Interference does not respect borders. Our cross-border monitoring approach "
            "combines sensors on both sides of a boundary with coordinated analysis to "
            "locate sources, identify their characteristics and support resolution between "
            "operators and regulators.\n\n"
            "The platform maintains a shared evidence record, time-aligned across sites, "
            "so discussions are based on the same measurements. Alerts can be routed to "
            "the right national authority or operator team.\n\n"
            "Deployments can be standalone or integrated into existing national spectrum "
            "monitoring infrastructure."
        ),
        "features": (
            "Coordinated multi-site spectrum monitoring\n"
            "Direction finding and source localisation\n"
            "Time-aligned shared evidence records\n"
            "Cross-border alert routing and workflows\n"
            "Integration with national monitoring systems\n"
            "Historical analysis and recurring-interference detection"
        ),
        "outcomes": (
            "Faster localisation of cross-border sources\n"
            "Shared evidence for regulator coordination\n"
            "Less disruption to licensed services"
        ),
        "icon": "bi-wifi-off",
        "status": "live",
        "order": 3,
    },
    {
        "category": "telecom-intelligence",
        "name": "Private LTE/5G Network Design",
        "slug": "private-lte-5g-design",
        "tagline": "Private networks engineered for critical operations.",
        "summary": (
            "End-to-end design of private LTE and 5G networks for industrial sites, ports, "
            "utilities and campuses — from RF planning to integration."
        ),
        "description": (
            "Public networks are not built for the determinism, coverage and control that "
            "industrial operations need. We design private LTE and 5G networks around your "
            "sites, devices and traffic — not the other way around.\n\n"
            "Our work covers spectrum options, RF propagation, site and antenna placement, "
            "core and transport architecture, security, SIM/eSIM management and integration "
            "with existing OT systems. We validate the design with predictive modelling and "
            "on-site survey.\n\n"
            "The result is a network plan your team can procure, deploy and operate with "
            "confidence."
        ),
        "features": (
            "Requirements capture and use-case mapping\n"
            "Spectrum strategy and RF propagation planning\n"
            "Site, antenna and capacity design\n"
            "Core, transport and security architecture\n"
            "SIM/eSIM and device onboarding design\n"
            "Integration with SCADA, CCTV and mobile assets"
        ),
        "outcomes": (
            "A private network aligned to operational needs\n"
            "Predictable coverage and performance\n"
            "A clear path from design to deployment"
        ),
        "icon": "bi-router",
        "status": "live",
        "order": 4,
    },
    # ------------------------------------------------------------------ future
    {
        "category": "future-solutions",
        "name": "SmartAirSense",
        "slug": "smartairsense",
        "tagline": "Air quality and HVAC intelligence for healthier spaces.",
        "summary": (
            "A sensing and analytics platform for indoor air quality, ventilation "
            "performance and HVAC energy efficiency."
        ),
        "description": (
            "SmartAirSense brings together air-quality sensors, occupancy data and HVAC "
            "telemetry to keep spaces healthy without wasting energy. It is being designed "
            "for offices, hospitals, schools and industrial facilities."
        ),
        "features": (
            "PM2.5, CO₂, VOC, temperature and humidity sensing\n"
            "Ventilation performance and occupancy analytics\n"
            "HVAC optimisation recommendations\n"
            "Health and comfort dashboards"
        ),
        "outcomes": (
            "Healthier indoor environments\n"
            "Lower HVAC energy use\n"
            "Evidence for building performance reporting"
        ),
        "icon": "bi-wind",
        "status": "roadmap",
        "order": 1,
    },
    {
        "category": "future-solutions",
        "name": "TrackSense",
        "slug": "tracksense",
        "tagline": "Know where every mobile asset is — and how it is behaving.",
        "summary": (
            "Asset and fleet tracking with condition sensing, geofencing and utilisation "
            "analytics for field operations."
        ),
        "description": (
            "TrackSense extends the MarkSense platform to mobile assets: vehicles, "
            "generators, trailers and field equipment. Location, utilisation and condition "
            "come together in one operational view."
        ),
        "features": (
            "GPS and multi-constellation tracking\n"
            "Geofencing and route history\n"
            "Utilisation and idle-time analytics\n"
            "Condition and fuel monitoring"
        ),
        "outcomes": (
            "Better utilisation of mobile assets\n"
            "Faster response to misuse or theft\n"
            "Lower fuel and maintenance costs"
        ),
        "icon": "bi-geo-alt-fill",
        "status": "roadmap",
        "order": 2,
    },
    {
        "category": "future-solutions",
        "name": "ThunderAlert",
        "slug": "thunderalert",
        "tagline": "Early warning for lightning and severe weather.",
        "summary": (
            "Localised lightning detection and severe-weather alerting for field crews, "
            "sites and critical operations."
        ),
        "description": (
            "ThunderAlert combines lightning detection, weather data and site rules to warn "
            "teams before dangerous weather arrives — with clear, actionable alerts."
        ),
        "features": (
            "Local lightning detection and distance tracking\n"
            "Site-specific severe-weather alerts\n"
            "Crew check-in and evacuation workflows\n"
            "Historical weather and incident logs"
        ),
        "outcomes": (
            "Safer field operations\n"
            "Less weather-related downtime\n"
            "Auditable safety response records"
        ),
        "icon": "bi-cloud-lightning-rain",
        "status": "roadmap",
        "order": 3,
    },
    {
        "category": "future-solutions",
        "name": "SmartBoilerMonitor",
        "slug": "smartboilermonitor",
        "tagline": "Efficiency and safety insight for thermal systems.",
        "summary": (
            "Continuous monitoring of boiler performance, fuel use and safety-critical "
            "conditions for industrial steam systems."
        ),
        "description": (
            "SmartBoilerMonitor tracks combustion efficiency, steam quality and safety "
            "interlocks in real time, helping operators reduce fuel use and avoid avoidable "
            "shutdowns."
        ),
        "features": (
            "Combustion efficiency and stack monitoring\n"
            "Steam quality and blowdown analytics\n"
            "Safety interlock and trip monitoring\n"
            "Fuel-use and emissions reporting"
        ),
        "outcomes": (
            "Lower fuel consumption\n"
            "Fewer boiler trips and unplanned outages\n"
            "Better emissions and safety records"
        ),
        "icon": "bi-thermometer-half",
        "status": "roadmap",
        "order": 4,
    },
    {
        "category": "future-solutions",
        "name": "PumpTwin",
        "slug": "pumptwin",
        "tagline": "A digital twin for every pump in your fleet.",
        "summary": (
            "A physics-informed digital twin that models pump performance, detects "
            "degradation and recommends operating set-points."
        ),
        "description": (
            "PumpTwin combines pump curves, operating data and vibration signatures in a "
            "live model of each unit, revealing efficiency loss and cavitation long before "
            "failure."
        ),
        "features": (
            "Live pump-curve and efficiency modelling\n"
            "Cavitation and wear detection\n"
            "Optimal set-point recommendations\n"
            "Fleet-wide performance comparison"
        ),
        "outcomes": (
            "Lower pumping energy costs\n"
            "Extended pump life\n"
            "Fewer emergency repairs"
        ),
        "icon": "bi-droplet-half",
        "status": "roadmap",
        "order": 5,
    },
]

SERVICES = [
    {
        "title": "Advisory & Assessment",
        "summary": (
            "Start with evidence. We audit energy use, asset condition, pipeline integrity "
            "and security exposure, then turn the findings into a prioritised roadmap."
        ),
        "icon": "bi-clipboard-data",
        "features": (
            "Energy and efficiency audits\n"
            "Asset criticality and condition assessments\n"
            "Cathodic protection and pipeline integrity surveys\n"
            "Security risk and coverage assessments\n"
            "Technology and vendor-neutral roadmaps"
        ),
        "order": 1,
    },
    {
        "title": "Solution Design & Engineering",
        "summary": (
            "We design the sensing, connectivity and analytics architecture around your "
            "sites, constraints and operating model — not a fixed product template."
        ),
        "icon": "bi-rulers",
        "features": (
            "Sensor selection and placement\n"
            "Network and connectivity design\n"
            "Digital twin scoping and data modelling\n"
            "Private LTE/5G RF planning\n"
            "Cyber-security architecture"
        ),
        "order": 2,
    },
    {
        "title": "Integration & Deployment",
        "summary": (
            "From first installation to full commissioning, our field and platform teams "
            "deliver the system and connect it to the tools you already use."
        ),
        "icon": "bi-tools",
        "features": (
            "Field installation and commissioning\n"
            "SCADA, historian, ERP and CMMS integration\n"
            "Edge and cloud deployment\n"
            "Data migration and validation\n"
            "Factory and site acceptance testing"
        ),
        "order": 3,
    },
    {
        "title": "Managed Monitoring",
        "summary": (
            "Let our operations centre watch the data. We triage alerts, investigate "
            "anomalies and keep your teams focused on decisions that need a human."
        ),
        "icon": "bi-headset",
        "features": (
            "24/7 remote monitoring\n"
            "Alert triage and escalation\n"
            "Condition and performance reporting\n"
            "Preventive action recommendations\n"
            "Service-level agreements"
        ),
        "order": 4,
    },
    {
        "title": "AI & Advanced Analytics",
        "summary": (
            "Purpose-built models for asset failure, energy waste, intrusion and network "
            "degradation — trained on your data and explained in language your teams use."
        ),
        "icon": "bi-cpu",
        "features": (
            "Predictive maintenance models\n"
            "Computer vision and video analytics\n"
            "Anomaly detection and forecasting\n"
            "Physics-informed digital twins\n"
            "Model monitoring and retraining"
        ),
        "order": 5,
    },
    {
        "title": "Training & Support",
        "summary": (
            "A platform is only as good as the people using it. We build capability, "
            "document the system and stay available long after go-live."
        ),
        "icon": "bi-mortarboard",
        "features": (
            "Operator and engineer training\n"
            "Runbooks and documentation\n"
            "Remote and on-site support\n"
            "Preventive maintenance of the monitoring system\n"
            "Continuous improvement reviews"
        ),
        "order": 6,
    },
]

VALUES = [
    {
        "title": "Safety by design",
        "description": (
            "Our systems operate around people and high-consequence equipment. Safety is "
            "a design constraint, not a feature added at the end."
        ),
        "icon": "bi-shield-check",
        "order": 1,
    },
    {
        "title": "Evidence over noise",
        "description": (
            "An alert should mean something. We tune for precision, attach the evidence and "
            "respect the attention of the people on the ground."
        ),
        "icon": "bi-bullseye",
        "order": 2,
    },
    {
        "title": "Interoperable by default",
        "description": (
            "Your data should not be trapped. We build on open standards and integrate with "
            "the systems your teams already trust."
        ),
        "icon": "bi-puzzle",
        "order": 3,
    },
    {
        "title": "Partnership for the long run",
        "description": (
            "Critical infrastructure is a decades-long commitment. We stay engaged through "
            "deployment, operation and continuous improvement."
        ),
        "icon": "bi-people",
        "order": 4,
    },
]

STEPS = [
    {
        "title": "Sense",
        "description": (
            "Instrument assets, sites and environments with the right mix of sensors, "
            "cameras, meters and remote monitoring units."
        ),
        "icon": "bi-broadcast-pin",
        "order": 1,
    },
    {
        "title": "Connect",
        "description": (
            "Move data securely from field to platform over cellular, satellite, private "
            "LTE/5G or your existing OT network."
        ),
        "icon": "bi-diagram-3",
        "order": 2,
    },
    {
        "title": "Understand",
        "description": (
            "Fuse physics, engineering context and AI to turn raw signals into asset health, "
            "risk and performance insight."
        ),
        "icon": "bi-cpu",
        "order": 3,
    },
    {
        "title": "Act",
        "description": (
            "Put insight in front of the right people with prioritised alerts, workflows "
            "and clear recommendations."
        ),
        "icon": "bi-lightning-charge",
        "order": 4,
    },
]

TEAM_ROLES = [
    {
        "title": "Field & Instrumentation Engineering",
        "description": (
            "Engineers who understand what it takes to install, calibrate and maintain "
            "sensing systems in live industrial environments."
        ),
        "icon": "bi-wrench-adjustable",
        "order": 1,
    },
    {
        "title": "Data Science & AI",
        "description": (
            "Machine learning and signal-processing specialists building models that "
            "explain themselves and hold up in the field."
        ),
        "icon": "bi-cpu",
        "order": 2,
    },
    {
        "title": "Software & Platform Engineering",
        "description": (
            "Full-stack, cloud and edge engineers who keep the platform secure, fast and "
            "reliable at scale."
        ),
        "icon": "bi-code-slash",
        "order": 3,
    },
    {
        "title": "Security & Compliance",
        "description": (
            "OT security, regulatory and integrity specialists who make sure every "
            "deployment meets its obligations."
        ),
        "icon": "bi-shield-lock",
        "order": 4,
    },
    {
        "title": "Customer Success & Support",
        "description": (
            "Operators and support engineers who stay close to customers through "
            "commissioning, training and daily use."
        ),
        "icon": "bi-headset",
        "order": 5,
    },
]

MILESTONES = [
    {
        "year": "2019",
        "title": "Founded with a field-first mindset",
        "description": (
            "MarkSense started by helping industrial teams make sense of data that was "
            "already being collected but rarely used."
        ),
        "order": 1,
    },
    {
        "year": "2021",
        "title": "MarkVision launched",
        "description": (
            "Our energy management platform moved from pilot to production, giving "
            "operators a live view of consumption and savings."
        ),
        "order": 2,
    },
    {
        "year": "2023",
        "title": "Digital twins and pipeline integrity",
        "description": (
            "MarkTwin and our pipeline assessment services joined the portfolio, connecting "
            "engineering models to real-time condition."
        ),
        "order": 3,
    },
    {
        "year": "2026",
        "title": "One platform, six industries",
        "description": (
            "MarkSense now supports energy, infrastructure, pipelines, security, telecom "
            "and emerging applications from a unified sensing and analytics platform."
        ),
        "order": 4,
    },
]

FAQS = [
    {
        "question": "How quickly can a deployment start?",
        "answer": (
            "Most engagements begin with a scoping call and a site or data assessment within "
            "two to four weeks. A focused pilot can often be live within six to eight weeks, "
            "depending on site access, procurement and connectivity."
        ),
        "order": 1,
    },
    {
        "question": "Will your solutions work with our existing systems?",
        "answer": (
            "Yes. MarkSense is designed to integrate with common SCADA, historian, ERP, CMMS, "
            "GIS and VMS platforms. We assess your environment during design and use open "
            "standards wherever possible."
        ),
        "order": 2,
    },
    {
        "question": "Can you support remote or off-grid sites?",
        "answer": (
            "Yes. Our remote monitoring units can run on solar and battery power and "
            "communicate over cellular or satellite links. We design for the connectivity "
            "that is actually available at each site."
        ),
        "order": 3,
    },
    {
        "question": "How do you handle data security and ownership?",
        "answer": (
            "Your data remains yours. We use encrypted transport, role-based access and "
            "secure deployment options including on-premise and private cloud. Security "
            "architecture is agreed during design and documented for your team."
        ),
        "order": 4,
    },
    {
        "question": "Do you offer pilots before a full rollout?",
        "answer": (
            "We do. A bounded pilot is often the fastest way to prove value. We agree on "
            "success measures up front, deploy on a representative asset or site, and review "
            "the results with your team before scaling."
        ),
        "order": 5,
    },
]

STATS = [
    {"value": "18", "suffix": "+", "label": "Specialised solutions", "icon": "bi-grid-3x3-gap", "order": 1},
    {"value": "6", "suffix": "", "label": "Industries served", "icon": "bi-globe2", "order": 2},
    {"value": "24/7", "suffix": "", "label": "Monitoring & support", "icon": "bi-headset", "order": 3},
    {"value": "99.9", "suffix": "%", "label": "Platform availability target", "icon": "bi-activity", "order": 4},
]

INDUSTRIES = [
    {"name": "Energy & Utilities", "icon": "bi-lightning-charge", "order": 1},
    {"name": "Oil & Gas", "icon": "bi-fuel-pump", "order": 2},
    {"name": "Telecom", "icon": "bi-broadcast", "order": 3},
    {"name": "Manufacturing", "icon": "bi-gear-wide-connected", "order": 4},
    {"name": "Government & Defence", "icon": "bi-bank", "order": 5},
    {"name": "Smart Infrastructure", "icon": "bi-buildings", "order": 6},
]

PAGE_HEADERS = [
    {
        "key": "about",
        "eyebrow": "About MarkSense",
        "title": "We make the invisible visible.",
        "subtitle": (
            "MarkSense exists to give the people who run critical infrastructure a clear, "
            "early and trustworthy view of what is happening inside their assets."
        ),
        "image": "about/office.jpg",
    },
    {
        "key": "solutions",
        "eyebrow": "Our solutions",
        "title": "Intelligence for every critical layer.",
        "subtitle": (
            "From the substation to the pipeline right-of-way, from the perimeter fence to "
            "the radio access network — one sensing platform, many operational answers."
        ),
        "image": CATEGORY_IMAGES["infrastructure-management"],
    },
    {
        "key": "services",
        "eyebrow": "How we work with you",
        "title": "From first survey to 24/7 operations.",
        "subtitle": (
            "We stay with you across the full lifecycle: assessment, design, deployment, "
            "integration and the years of operation that follow."
        ),
        "image": "about/office.jpg",
    },
    {
        "key": "contact",
        "eyebrow": "Contact MarkSense",
        "title": "Let's talk about what you're protecting.",
        "subtitle": (
            "Tell us about your sites, assets or the problem keeping you up at night. We "
            "will come back with a practical next step — not a generic brochure."
        ),
        "image": CATEGORY_IMAGES["premise-security"],
    },
]


class Command(BaseCommand):
    help = "Populate the MarkSense website with launch content."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing website content before seeding.",
        )
        parser.add_argument(
            "--no-user",
            action="store_true",
            help="Do not create the demo admin account.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            self.stdout.write("Removing existing content…")
            Solution.objects.all().delete()
            SolutionCategory.objects.all().delete()
            Service.objects.all().delete()
            Value.objects.all().delete()
            ApproachStep.objects.all().delete()
            TeamRole.objects.all().delete()
            Milestone.objects.all().delete()
            Faq.objects.all().delete()
            Stat.objects.all().delete()
            Industry.objects.all().delete()
            PageHeader.objects.all().delete()
            HeroSection.objects.all().delete()
            AboutPage.objects.all().delete()
            SiteSettings.objects.all().delete()

        self._site_settings()
        self._hero()
        self._about()
        self._page_headers()
        self._categories()
        self._solutions()
        self._services()
        self._values()
        self._steps()
        self._team_roles()
        self._milestones()
        self._faqs()
        self._stats()
        self._industries()

        if not options["no_user"]:
            self._admin_user()

        self.stdout.write(self.style.SUCCESS("MarkSense content is ready."))

    # ------------------------------------------------------------------ helpers
    def _site_settings(self):
        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                "company_name": "MarkSense",
                "tagline": "Sensing the future of critical infrastructure",
                "email": "hello@marksense.io",
                "sales_email": "sales@marksense.io",
                "phone": "+92 51 111 000 000",
                "address": "MarkSense HQ, Innovation Avenue, Islamabad, Pakistan",
                "office_hours": "Monday – Friday, 9:00 – 18:00 (PKT)",
                "linkedin_url": "https://www.linkedin.com/",
                "x_url": "https://x.com/",
                "facebook_url": "",
                "youtube_url": "",
                "instagram_url": "",
                "footer_about": (
                    "MarkSense builds intelligent monitoring, predictive maintenance and "
                    "security platforms for the energy, infrastructure, pipeline and "
                    "telecom industries. We turn complex operational data into confident "
                    "decisions."
                ),
                "copyright_text": "© 2026 MarkSense. All rights reserved.",
                "cta_eyebrow": "Let's build something resilient",
                "cta_title": "Ready to see your operations in a new light?",
                "cta_text": (
                    "Talk to our specialists about your assets, sites and goals. We will "
                    "map the right sensing, analytics and protection strategy for you."
                ),
                "cta_label": "Book a consultation",
                "newsletter_text": (
                    "Monthly field notes on industrial AI, asset integrity and security."
                ),
            },
        )

    def _hero(self):
        HeroSection.objects.update_or_create(
            pk=1,
            defaults={
                "eyebrow": "Industrial AI · IoT · Digital twins",
                "title": "Sense what others miss.",
                "title_accent": "Protect what matters most.",
                "subtitle": (
                    "MarkSense unifies real-time monitoring, AI and digital twins to keep "
                    "critical assets healthy, pipelines secure and operations always on."
                ),
                "primary_cta_label": "Explore solutions",
                "primary_cta_url": "/solutions/",
                "secondary_cta_label": "Talk to an expert",
                "secondary_cta_url": "/contact/",
                "image": HERO_IMAGE,
                "image_alt": "Engineer working with a live industrial intelligence dashboard",
                "badge_value": "99.98%",
                "badge_label": "Asset uptime observed",
                "secondary_badge_value": "24/7",
                "secondary_badge_label": "Real-time monitoring",
            },
        )

    def _about(self):
        AboutPage.objects.update_or_create(
            pk=1,
            defaults={
                "story_title": "Built where physical assets meet intelligent software.",
                "story_body": (
                    "MarkSense began with a simple observation: the world's most critical "
                    "infrastructure is still monitored with fragmented tools, manual rounds "
                    "and reactive maintenance.\n\n"
                    "We bring sensing, computer vision, AI and digital twins together in one "
                    "operating picture — so engineers can see asset health in real time, "
                    "predict failures weeks in advance and respond with confidence.\n\n"
                    "Today our platforms support energy, pipeline, telecom and premise-security "
                    "teams across complex, high-consequence environments."
                ),
                "story_image": ABOUT_IMAGE,
                "story_image_alt": "MarkSense engineers collaborating around operations data",
                "mission": (
                    "To make every critical asset observable, predictable and protected — "
                    "through intelligent sensing that people can trust."
                ),
                "vision": (
                    "A world where no essential service fails without warning, and where "
                    "operators act on insight instead of guesswork."
                ),
                "approach_title": "One partner from sensor to decision.",
                "approach_body": (
                    "We combine field instrumentation, edge computing, secure connectivity, "
                    "AI models and human-centred dashboards. That means fewer vendors, faster "
                    "deployments and a single source of truth for your operations."
                ),
            },
        )

    def _page_headers(self):
        for item in PAGE_HEADERS:
            PageHeader.objects.update_or_create(key=item["key"], defaults=item)

    def _categories(self):
        for item in CATEGORIES:
            slug = item["slug"]
            defaults = {k: v for k, v in item.items() if k != "slug"}
            defaults["image"] = CATEGORY_IMAGES.get(slug, "")
            SolutionCategory.objects.update_or_create(slug=slug, defaults=defaults)

    def _solutions(self):
        for item in SOLUTIONS:
            category = SolutionCategory.objects.get(slug=item["category"])
            defaults = {k: v for k, v in item.items() if k not in ("category", "slug")}
            defaults["image"] = SOLUTION_IMAGES.get(item["slug"], "")
            defaults["image_alt"] = f"{item['name']} — {item['tagline']}"
            Solution.objects.update_or_create(
                slug=item["slug"],
                defaults={"category": category, **defaults},
            )

    def _services(self):
        for item in SERVICES:
            Service.objects.update_or_create(title=item["title"], defaults=item)

    def _values(self):
        for item in VALUES:
            Value.objects.update_or_create(title=item["title"], defaults=item)

    def _steps(self):
        for item in STEPS:
            ApproachStep.objects.update_or_create(title=item["title"], defaults=item)

    def _team_roles(self):
        for item in TEAM_ROLES:
            TeamRole.objects.update_or_create(title=item["title"], defaults=item)

    def _milestones(self):
        for item in MILESTONES:
            Milestone.objects.update_or_create(year=item["year"], defaults=item)

    def _faqs(self):
        for item in FAQS:
            Faq.objects.update_or_create(question=item["question"], defaults=item)

    def _stats(self):
        for item in STATS:
            Stat.objects.update_or_create(label=item["label"], defaults=item)

    def _industries(self):
        for item in INDUSTRIES:
            Industry.objects.update_or_create(name=item["name"], defaults=item)

    def _admin_user(self):
        User = get_user_model()
        username = os.environ.get("MARKSENSE_ADMIN_USER", "admin")
        email = os.environ.get("MARKSENSE_ADMIN_EMAIL", "admin@marksense.io")
        password = os.environ.get("MARKSENSE_ADMIN_PASSWORD", "MarkSense@2026")
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
                "first_name": "MarkSense",
                "last_name": "Admin",
            },
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(
                self.style.WARNING(
                    f"Demo staff account created — username: {username}  password: {password}"
                )
            )
            self.stdout.write(
                self.style.WARNING("Change this password before deploying to production.")
            )
        else:
            changed = False
            if not user.is_staff:
                user.is_staff = True
                changed = True
            if not user.is_superuser:
                user.is_superuser = True
                changed = True
            if changed:
                user.save()
