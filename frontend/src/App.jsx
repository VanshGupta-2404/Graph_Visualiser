import React, { useState, useEffect } from 'react';
import GraphView from './GraphView';
import ChatPanel from './ChatPanel';
import { getGraph } from './api';

function App() {
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  const [highlightNodes, setHighlightNodes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const data = await getGraph();
        setGraphData(data || { nodes: [], edges: [] });
      } catch (err) {
        console.error("Failed to load graph", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="relative w-full h-screen bg-slate-950 overflow-hidden font-sans">
      {/* Background Graph Layer */}
      <div className="absolute inset-0 z-0">
        {loading ? (
          <div className="flex items-center justify-center w-full h-full text-slate-500">
            <div className="animate-pulse flex flex-col items-center">
              <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mb-4"></div>
              <span>Initializing Knowledge Graph...</span>
            </div>
          </div>
        ) : (
          <GraphView elements={graphData} highlightNodes={highlightNodes} />
        )}
      </div>

      {/* Header Overlay */}
      <div className="absolute top-0 left-0 p-6 z-10 pointer-events-none">
        <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-300 drop-shadow-sm pb-1">
          Supply Chain Intelligence
        </h1>
        <p className="text-slate-400 mt-1 max-w-sm text-sm leading-relaxed">
          Ask questions in natural language. The graph will visualize the entities involved.
        </p>
      </div>

      {/* Right Chat Panel Layer */}
      <div className="absolute top-4 right-4 bottom-4 w-96 z-10 flex flex-col">
        <ChatPanel onNodesTargeted={(nodes) => setHighlightNodes(nodes)} />
      </div>
    </div>
  );
}

export default App;
