"""Six specialist software agents used by the hospital evacuation simulation."""
from dataclasses import dataclass
import networkx as nx

@dataclass
class Emergency:
    location: str
    kind: str
    severity: str

class EmergencyDetectionAgent:
    name = "Emergency Detection Agent"
    def process(self, emergencies):
        # Hazards are entered manually to simulate sensor/operator reports.
        blocked = {e.location for e in emergencies if e.severity in ("High", "Critical")}
        messages = [f"{e.kind} reported at {e.location} ({e.severity})." for e in emergencies]
        return blocked, messages

class PatientAssessmentAgent:
    name = "Patient Assessment Agent"
    def assess(self, p):
        score = 1
        score += {"Independent":0,"Wheelchair":2,"Bedridden":4,"Critical care":5}.get(p["mobility"],0)
        score += {"Child":1,"Adult":0,"Elderly":2}.get(p["age_group"],0)
        score += {"Low":0,"Medium":1,"High":2}.get(p["medical_dependency"],0)
        if p["location"] == "F1_ICU": score += 1
        return score
    def category(self, p):
        s = self.assess(p)
        if s >= 8: return "Priority 1 – intensive assistance"
        if s >= 6: return "Priority 2 – assisted evacuation"
        if s >= 4: return "Priority 3 – supported evacuation"
        return "Priority 4 – standard guidance"

class RoutePlanningAgent:
    name = "Route Planning Agent"
    def find_route(self, graph, start, blocked, mobility):
        if start in blocked:
            return None, None, "Starting location is hazardous; trained on-site staff must follow the hospital incident plan."
        candidates = []
        for exit_node in ("G_ExitA", "G_ExitB"):
            g = graph.copy()
            g.remove_nodes_from([n for n in blocked if n in g])
            if mobility in ("Wheelchair", "Bedridden", "Critical care"):
                for u,v,d in list(g.edges(data=True)):
                    if not d.get("accessible", False): g.remove_edge(u,v)
            try:
                path = nx.shortest_path(g, start, exit_node, weight="weight")
                cost = nx.path_weight(g, path, weight="weight")
                candidates.append((cost,path,exit_node))
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                pass
        if not candidates:
            return None, None, "No route found in this sample map. Staff intervention is required."
        cost,path,exit_node = min(candidates, key=lambda x:x[0])
        return path,cost,f"Lowest-cost available route to {exit_node}."

class StaffResourceAgent:
    name = "Staff & Resource Agent"
    def allocate(self, patients, staff_count, wheelchair_count, stretcher_count):
        staff, chairs, stretchers = staff_count, wheelchair_count, stretcher_count
        allocations = {}
        for p in sorted(patients, key=lambda x:x["priority_score"], reverse=True):
            needs=[]
            if p["mobility"] == "Wheelchair":
                if chairs: chairs-=1; needs.append("wheelchair")
                else: needs.append("wheelchair required – unavailable")
            elif p["mobility"] in ("Bedridden","Critical care"):
                if stretchers: stretchers-=1; needs.append("stretcher / approved clinical transfer")
                else: needs.append("stretcher required – unavailable")
            if p["mobility"] != "Independent" or p["priority_score"] >= 5:
                if staff: staff-=1; needs.append("1 staff member")
                else: needs.append("staff assistance required – not allocated")
            allocations[p["id"]] = ", ".join(needs) if needs else "Self-evacuation guidance"
        return allocations

class AlarmCommunicationAgent:
    name = "Alarm & Communication Agent"
    def create_alerts(self, emergencies, patient_routes):
        alerts=[f"ZONE ALERT: {e.kind} at {e.location}. Avoid the affected area and follow staff instructions." for e in emergencies]
        for p in patient_routes:
            if p["route"]: alerts.append(f"{p['name']}: follow the assigned route to {p['exit']}; support: {p['resource']}.")
            else: alerts.append(f"{p['name']}: automated route unavailable. Staff intervention required.")
        return alerts

class MonitoringCoordinationAgent:
    name = "Monitoring & Coordination Agent"
    def summarize(self, emergencies, routed, total):
        if not emergencies: return "No active emergency. Monitoring simulation is idle."
        return f"{len(emergencies)} active hazard(s) | {routed}/{total} patient route(s) found. Re-run after any hazard, patient, or resource update."
