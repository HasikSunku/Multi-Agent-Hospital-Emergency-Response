"""Illustrative three-floor hospital graph and schematic layout."""
import networkx as nx

NODES = {
    "G_Lobby": {"label":"Main Lobby", "floor":"Ground", "kind":"assembly"},
    "G_OPD": {"label":"OPD", "floor":"Ground", "kind":"ward"},
    "G_ER": {"label":"Emergency Dept.", "floor":"Ground", "kind":"ward"},
    "G_Corridor": {"label":"Ground Corridor", "floor":"Ground", "kind":"corridor"},
    "G_Ramp": {"label":"Accessible Ramp", "floor":"Ground", "kind":"ramp"},
    "G_ExitA": {"label":"Exit A", "floor":"Ground", "kind":"exit"},
    "G_ExitB": {"label":"Exit B", "floor":"Ground", "kind":"exit"},
    "F1_Ward": {"label":"General Ward", "floor":"First", "kind":"ward"},
    "F1_ICU": {"label":"ICU", "floor":"First", "kind":"icu"},
    "F1_Corridor": {"label":"First Floor Corridor", "floor":"First", "kind":"corridor"},
    "F1_StairA": {"label":"Staircase A", "floor":"First", "kind":"stairs"},
    "F1_StairB": {"label":"Staircase B", "floor":"First", "kind":"stairs"},
    "F1_EvacLift": {"label":"Designated Evacuation Lift", "floor":"First", "kind":"evac_lift"},
    "F2_Pediatrics": {"label":"Pediatrics", "floor":"Second", "kind":"ward"},
    "F2_Maternity": {"label":"Maternity", "floor":"Second", "kind":"ward"},
    "F2_Corridor": {"label":"Second Floor Corridor", "floor":"Second", "kind":"corridor"},
    "F2_StairA": {"label":"Staircase A", "floor":"Second", "kind":"stairs"},
    "F2_StairB": {"label":"Staircase B", "floor":"Second", "kind":"stairs"},
    "F2_EvacLift": {"label":"Designated Evacuation Lift", "floor":"Second", "kind":"evac_lift"},
}
POSITIONS = {
    "G_Lobby":(0,0), "G_OPD":(-2,0), "G_ER":(2,0), "G_Corridor":(0,-1), "G_Ramp":(-1,-2), "G_ExitA":(-2,-3), "G_ExitB":(2,-3),
    "F1_Ward":(-2,3), "F1_ICU":(2,3), "F1_Corridor":(0,2), "F1_StairA":(-2,1), "F1_StairB":(2,1), "F1_EvacLift":(0,4),
    "F2_Pediatrics":(-2,7), "F2_Maternity":(2,7), "F2_Corridor":(0,6), "F2_StairA":(-2,5), "F2_StairB":(2,5), "F2_EvacLift":(0,8),
}

def build_graph():
    g = nx.Graph()
    for n, d in NODES.items(): g.add_node(n, **d)
    edges = [
        ("G_OPD","G_Lobby",2,True),("G_ER","G_Lobby",2,True),("G_OPD","G_Corridor",2,True),("G_ER","G_Corridor",2,True),
        ("G_Corridor","G_Ramp",2,True),("G_Ramp","G_ExitA",2,True),("G_Corridor","G_ExitB",3,True),("G_Lobby","G_ExitB",4,True),
        ("G_OPD","F1_StairA",3,False),("G_ER","F1_StairB",3,False),("G_Lobby","F1_EvacLift",4,True),
        ("F1_Ward","F1_Corridor",2,True),("F1_ICU","F1_Corridor",2,True),("F1_Corridor","F1_StairA",2,False),
        ("F1_Corridor","F1_StairB",2,False),("F1_Corridor","F1_EvacLift",2,True),
        ("F1_Ward","F1_EvacLift",4,True),("F1_ICU","F1_EvacLift",4,True),
        ("F1_StairA","F2_StairA",3,False),("F1_StairB","F2_StairB",3,False),("F1_EvacLift","F2_EvacLift",3,True),
        ("F2_Pediatrics","F2_Corridor",2,True),("F2_Maternity","F2_Corridor",2,True),
        ("F2_Corridor","F2_StairA",2,False),("F2_Corridor","F2_StairB",2,False),("F2_Corridor","F2_EvacLift",2,True),
        ("F2_Pediatrics","F2_EvacLift",4,True),("F2_Maternity","F2_EvacLift",4,True),
    ]
    for a,b,cost,accessible in edges: g.add_edge(a,b,weight=cost,accessible=accessible)
    return g
