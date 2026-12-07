# SafeCampus AI – Hospital Emergency Response & Evacuation

An advanced educational simulation using Streamlit, Python, six cooperating software agents, patient-specific route planning, simulated alarms, resource allocation, and Dijkstra's algorithm.

## Files
- `app.py` – Streamlit dashboard and orchestration
- `agents.py` – six specialist agents
- `hospital_map.py` – illustrative three-floor weighted graph
- `requirements.txt` – Python dependencies

## Run on Windows / VS Code
1. Extract the ZIP and open the `SafeCampus_AI_Hospital` folder in VS Code.
2. Open Terminal → New Terminal.
3. Create an environment: `py -m venv .venv`
4. Activate it: `\.venv\Scripts\Activate.ps1` (PowerShell), or `.venv\Scripts\activate.bat` (Command Prompt).
5. Install packages: `pip install -r requirements.txt`
6. Run: `streamlit run app.py`
7. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Demonstration
1. In the Patients tab, inspect the fictional patient profiles.
2. In the sidebar, add a Fire hazard at `F1_Corridor`.
3. Add another hazard, such as Gas leakage at `F2_Corridor`.
4. Set available staff, wheelchairs, and stretchers.
5. In Command dashboard, click **Run multi-agent response**.
6. Review the patient-specific routes and support assignments.
7. Open Agent coordination and Alarms & alerts to explain the agents.
8. Remove a hazard or edit a patient and run again to demonstrate dynamic replanning.

## Six agents
1. Emergency Detection – processes manually entered simulated hazards; High/Critical nodes are blocked.
2. Patient Assessment – computes a transparent demonstration score from age group, mobility, and medical dependency.
3. Route Planning – runs Dijkstra to either ground-floor exit; excludes stairs for wheelchair, bedridden, and critical-care profiles.
4. Staff & Resource – allocates simulated staff, wheelchairs, and stretchers in priority order.
5. Alarm & Communication – generates zone alerts and patient-specific messages.
6. Monitoring & Coordination – summarizes hazard count and route coverage.

## AI concepts
Multi-agent systems, intelligent agents, environment/state representation, weighted graphs, Dijkstra's shortest-path search, rule-based reasoning, priority-based resource allocation, and dynamic replanning.

## Safety and scope
This is **not** a real hospital evacuation or life-safety system. It uses a fictional map, fictional patient data, manually entered hazards, and illustrative route costs. It does not connect to sensors, CCTV, GPS, real patient records, physical alarms, or staff tracking. The priority score is not a clinical triage scale. Real deployment requires hospital safety experts, clinical governance, fire authorities, accessibility review, validated floor plans, and extensive testing. Official hospital procedures and trained staff always take precedence. Ordinary lifts and escalators must never be assumed safe during a fire; only routes and evacuation lifts approved by the hospital's safety plan may be used.
