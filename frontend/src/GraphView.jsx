import React, { useEffect, useRef } from 'react';
import CytoscapeComponent from 'react-cytoscapejs';

export default function GraphView({ elements, highlightNodes }) {
  const cyRef = useRef(null);

  const stylesheet = [
    {
      selector: 'node',
      style: {
        'label': 'data(id)',
        'color': '#cbd5e1',
        'font-family': 'Inter, sans-serif',
        'font-size': '10px',
        'text-halign': 'center',
        'text-valign': 'center',
        'background-color': '#1e293b',
        'border-width': 2,
        'border-color': '#3b82f6',
        'width': 40,
        'height': 40,
        'text-outline-color': '#0f172a',
        'text-outline-width': 2,
        'transition-property': 'background-color, border-color, width, height',
        'transition-duration': '300ms'
      }
    },
    {
      selector: 'node[type="SalesOrder"]',
      style: { 'background-color': '#0ea5e9', 'border-color': '#0284c7' }
    },
    {
      selector: 'node[type="Delivery"]',
      style: { 'background-color': '#f59e0b', 'border-color': '#d97706' }
    },
    {
      selector: 'node[type="Invoice"]',
      style: { 'background-color': '#10b981', 'border-color': '#059669' }
    },
    {
      selector: 'node[type="Payment"]',
      style: { 'background-color': '#8b5cf6', 'border-color': '#6d28d9' }
    },
    {
      selector: 'node[type="Product"]',
      style: { 'background-color': '#ec4899', 'border-color': '#db2777' }
    },
    {
      selector: 'node[type="Customer"]',
      style: { 'background-color': '#f43f5e', 'border-color': '#e11d48' }
    },
    {
      selector: 'edge',
      style: {
        'width': 1.5,
        'line-color': '#334155',
        'target-arrow-color': '#334155',
        'target-arrow-shape': 'triangle',
        'curve-style': 'bezier',
        'transition-property': 'line-color, target-arrow-color, width',
        'transition-duration': '300ms'
      }
    },
    {
      selector: '.highlighted',
      style: {
        'background-color': '#eab308',
        'border-color': '#ca8a04',
        'width': 50,
        'height': 50,
        'border-width': 4,
        'z-index': 999
      }
    },
    {
      selector: '.highlighted-edge',
      style: {
        'line-color': '#eab308',
        'target-arrow-color': '#eab308',
        'width': 3,
        'z-index': 998
      }
    },
    {
      selector: '.dimmed',
      style: {
        'opacity': 0.15
      }
    }
  ];

  useEffect(() => {
    if (!cyRef.current) return;
    const cy = cyRef.current;

    cy.elements().removeClass('highlighted highlighted-edge dimmed');

    if (highlightNodes && highlightNodes.length > 0) {
      const collection = cy.collection();
      highlightNodes.forEach(id => {
        const node = cy.getElementById(id);
        if (node.length > 0) {
          collection.merge(node);
          collection.merge(node.connectedEdges());
          collection.merge(node.connectedEdges().connectedNodes());
        }
      });

      if (collection.length > 0) {
        cy.elements().not(collection).addClass('dimmed');
        collection.nodes().addClass('highlighted');
        collection.edges().addClass('highlighted-edge');
        
        cy.animate({
          fit: { eles: collection, padding: 80 },
          duration: 500
        });
      }
    } else {
      cy.animate({ fit: { padding: 40 }, duration: 500 });
    }
  }, [highlightNodes, elements]);

  if (!elements || (!elements.nodes?.length && !elements.edges?.length)) {
    return null;
  }

  const layout = {
    name: 'cose',
    idealEdgeLength: 100,
    nodeOverlap: 20,
    refresh: 20,
    fit: true,
    padding: 40,
    randomize: false,
    componentSpacing: 100,
    nodeRepulsion: 400000,
    edgeElasticity: 100,
    nestingFactor: 5,
  };

  return (
    <CytoscapeComponent
      elements={CytoscapeComponent.normalizeElements(elements)}
      stylesheet={stylesheet}
      style={{ width: '100%', height: '100%' }}
      layout={layout}
      cy={(cy) => { cyRef.current = cy; }}
      wheelSensitivity={0.1}
    />
  );
}
