
import os
import pandas
import networkx
import matplotlib.pyplot as plt
from pyvis.network import Network
import math


# Data Path
currentWorkingDirectory = os.getcwd()
json_path = os.path.join(currentWorkingDirectory, "..", "data", "events", "events_England.json")

json_path = os.path.abspath(json_path)


# Methods

def startPassNode(df, index):

    x = accuratePassesdf["positions"].iloc[index][0]["x"]
    y = accuratePassesdf["positions"].iloc[index][0]["y"]

    return (x, y)

def endPassNode(df, index):

    x = accuratePassesdf["positions"].iloc[index][1]["x"]
    y = accuratePassesdf["positions"].iloc[index][1]["y"]

    return (x, y)

def createPythonDiGraph(df):

    passGraph = {}
    totalpasses = len(df)


    for i in range(totalpasses):
        startNode = startPassNode(df, i)
        endNode = endPassNode(df, i)

        passGraph.setdefault(startNode, {})

        passCount = passGraph[startNode].setdefault(endNode, 0)
        passCount += 1
        passGraph[startNode][endNode] = passCount

        if (i%10000 == 0):
            print(i/totalpasses)

    return passGraph

def networkxFromPythonDiGraph(graph):

    passNet = networkx.Graph()

    for u, targets in graph.items():
        for v, w in targets.items():
            passNet.add_edge(u, v, weight = w)

    passNetString = networkx.relabel_nodes(passNet, lambda x: str(x))

    return passNetString

def toGML(networkxGraph, fileName):
    networkx.write_gml(networkxGraph, str(fileName)+".gml")

def binTuple(tuple, xDivisor, yDivisor):
    binx = math.floor(tuple[0]/xDivisor)
    biny = math.floor(tuple[1]/yDivisor)

    return (binx, biny)

def binPythonDiGraph(fullNodePythonGraph, xbins, ybins):
    xDivisor = 100/xbins
    yDivisor = 100/ybins

    binDiGraph = {}
    totalStartNodes = len(fullNodePythonGraph)

    for u, targets in fullNodePythonGraph.items():
        for v, w in targets.items():
            startNode = binTuple(u, xDivisor, yDivisor)
            endNode = binTuple(v, xDivisor, yDivisor)

            #creating Graph
            binDiGraph.setdefault(startNode, {})
            passCount = binDiGraph[startNode].setdefault(endNode, 0)
            passCount += w
            binDiGraph[startNode][endNode] = passCount

    return binDiGraph


# Filter event data
eventdf = pandas.read_json(json_path)
print(len(eventdf))
passesdf = eventdf[eventdf["eventId"] == 8]
print(len(passesdf))
passesdf = passesdf[passesdf["subEventName"] == "Simple pass"]
print(len(passesdf))
accuratePassesdf = passesdf[passesdf["tags"].apply(lambda tags: any(tag.get("id") == 1801 for tag in tags))]
print(len(accuratePassesdf))
chelseaPassesdf = accuratePassesdf[accuratePassesdf["teamId"] == 1610]
print(len(chelseaPassesdf))


# create python graph

passGraph = createPythonDiGraph(accuratePassesdf)
binPassGraph = binPythonDiGraph(passGraph, 11, 7)

print(binPassGraph)

# Create networkx graph

passNetString = networkxFromPythonDiGraph(binPassGraph)

print(len(passNetString.nodes()), len(passNetString.edges()))

toGML(passNetString, "binAll")

# Visualize networkx

#net = Network(height="750px", width="100%", bgcolor="#222222", font_color="white")
#net.toggle_physics(True)

#net.from_nx(passNetString)

#net.show("graph.html", notebook=False)
