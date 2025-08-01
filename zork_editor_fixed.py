#!/usr/bin/env python3
"""
Zork Map Editor - Fixed Version
A web-based visual editor for Zork game maps
"""

from flask import Flask, render_template_string, jsonify, request
import json
import os
import importlib.util
import sys

app = Flask(__name__)

# Global map data
map_data = {
    'rooms': {},
    'objects': {},
    'positions': {}
}

def load_game_data():
    """Load rooms and objects from the Zork game file"""
    global map_data
    
    try:
        # Try to import the game file
        spec = importlib.util.spec_from_file_location("zork_expanded", "zork_expanded.py")
        if spec and spec.loader:
            zork_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(zork_module)
            
            # Create a game instance
            game = zork_module.ZorkGame()
            
            # Load rooms
            for room_id, room in game.rooms.items():
                exits = {}
                for direction, target in room.exits.items():
                    exits[direction.value] = target
                    
                map_data['rooms'][room_id] = {
                    'id': room.id,
                    'name': room.name,
                    'description': room.description,
                    'flags': room.flags,
                    'exits': exits
                }
            
            # Load objects
            for obj_id, obj in game.objects.items():
                map_data['objects'][obj_id] = {
                    'id': obj.id,
                    'name': obj.name,
                    'description': obj.description,
                    'examine_text': obj.examine_text,
                    'flags': obj.flags,
                    'location': obj.location,
                    'size': obj.size,
                    'value': obj.value
                }
            
            # Generate initial positions
            generate_initial_positions()
            
            print(f"Loaded {len(map_data['rooms'])} rooms and {len(map_data['objects'])} objects")
            
    except Exception as e:
        print(f"Error loading game data: {e}")
        # Create some sample data if loading fails
        map_data['rooms']['west_of_house'] = {
            'id': 'west_of_house',
            'name': 'West of House',
            'description': 'You are standing in an open field west of a white house.',
            'flags': 1,
            'exits': {}
        }
        map_data['positions']['west_of_house'] = {'x': 2500, 'y': 2500}

def generate_initial_positions():
    """Generate initial positions for rooms"""
    if not map_data['rooms']:
        return
        
    # Start at center
    center_x = 2500
    center_y = 2500
    
    # Place rooms in a spiral pattern
    rooms = list(map_data['rooms'].keys())
    
    if rooms:
        # Place first room at center
        map_data['positions'][rooms[0]] = {'x': center_x, 'y': center_y}
        
        # Place other rooms in a spiral
        angle = 0
        radius = 200
        
        for i, room_id in enumerate(rooms[1:], 1):
            x = center_x + radius * (i % 10) * 0.8
            y = center_y + radius * (i // 10) * 0.8
            
            # Add some randomness
            import random
            x += random.randint(-50, 50)
            y += random.randint(-50, 50)
            
            map_data['positions'][room_id] = {'x': x, 'y': y}

# HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Zork Map Editor</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
            background: #1a1a1a;
            color: #fff;
            overflow: hidden;
        }
        
        #container {
            display: flex;
            height: 100vh;
        }
        
        #canvas-container {
            flex: 1;
            position: relative;
            overflow: hidden;
            background: #2a2a2a;
        }
        
        #map-canvas {
            cursor: grab;
            width: 100%;
            height: 100%;
        }
        
        #map-canvas:active {
            cursor: grabbing;
        }
        
        #sidebar {
            width: 400px;
            background: #333;
            padding: 20px;
            overflow-y: auto;
            box-shadow: -2px 0 10px rgba(0,0,0,0.5);
        }
        
        #toolbar {
            position: absolute;
            top: 10px;
            left: 10px;
            background: rgba(0,0,0,0.8);
            padding: 10px;
            border-radius: 5px;
            z-index: 100;
        }
        
        button {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 8px 16px;
            margin: 2px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        
        button:hover {
            background: #45a049;
        }
        
        button.danger {
            background: #f44336;
        }
        
        button.danger:hover {
            background: #da190b;
        }
        
        input, textarea, select {
            width: 100%;
            padding: 8px;
            margin: 5px 0;
            background: #444;
            border: 1px solid #666;
            color: #fff;
            border-radius: 4px;
            box-sizing: border-box;
        }
        
        textarea {
            min-height: 100px;
            resize: vertical;
        }
        
        .room-node {
            fill: #4CAF50;
            stroke: #fff;
            stroke-width: 2;
            cursor: pointer;
        }
        
        .room-node:hover {
            fill: #66BB6A;
        }
        
        .room-node.selected {
            fill: #FF9800;
            stroke: #FFE082;
            stroke-width: 3;
        }
        
        .room-label {
            fill: #fff;
            text-anchor: middle;
            font-size: 12px;
            pointer-events: none;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
        }
        
        .connection {
            stroke: #888;
            stroke-width: 2;
            fill: none;
            marker-end: url(#arrowhead);
        }
        
        .connection:hover {
            stroke: #fff;
            stroke-width: 3;
        }
        
        .exit-label {
            fill: #aaa;
            font-size: 10px;
            text-anchor: middle;
        }
        
        h2 {
            color: #4CAF50;
            margin-top: 0;
        }
        
        h3 {
            color: #888;
            margin-top: 20px;
        }
        
        .section {
            margin-bottom: 20px;
            padding: 15px;
            background: #3a3a3a;
            border-radius: 5px;
        }
        
        .item-list {
            max-height: 200px;
            overflow-y: auto;
            border: 1px solid #666;
            border-radius: 4px;
            padding: 10px;
            margin: 10px 0;
        }
        
        .item {
            padding: 5px;
            margin: 2px 0;
            background: #444;
            border-radius: 3px;
            cursor: pointer;
        }
        
        .item:hover {
            background: #555;
        }
        
        .flag-checkbox {
            margin: 5px 0;
        }
        
        .connection-editor {
            display: grid;
            grid-template-columns: 1fr 2fr 1fr;
            gap: 5px;
            align-items: center;
            margin: 5px 0;
        }
        
        #search-box {
            position: absolute;
            top: 10px;
            right: 430px;
            background: rgba(0,0,0,0.8);
            padding: 10px;
            border-radius: 5px;
        }
        
        .highlighted {
            animation: pulse 2s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0% { fill: #4CAF50; }
            50% { fill: #FFC107; }
            100% { fill: #4CAF50; }
        }
        
        #status {
            position: absolute;
            bottom: 10px;
            left: 10px;
            background: rgba(0,0,0,0.8);
            padding: 10px;
            border-radius: 5px;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div id="container">
        <div id="canvas-container">
            <div id="toolbar">
                <button onclick="addRoom()">Add Room</button>
                <button onclick="deleteSelected()" class="danger">Delete Selected</button>
                <button onclick="centerView()">Center View</button>
                <button onclick="autoLayout()">Auto Layout</button>
                <button onclick="saveMap()">Save Map</button>
                <button onclick="loadMap()">Load Map</button>
                <button onclick="reloadFromGame()">Reload from Game</button>
            </div>
            
            <div id="search-box">
                <input type="text" id="search" placeholder="Search rooms..." onkeyup="searchRooms()">
            </div>
            
            <div id="status">
                <span id="room-count">0 rooms</span> | 
                <span id="object-count">0 objects</span> |
                <span id="selected-info">No selection</span>
            </div>
            
            <svg id="map-canvas">
                <defs>
                    <marker id="arrowhead" markerWidth="10" markerHeight="7" 
                            refX="9" refY="3.5" orient="auto">
                        <polygon points="0 0, 10 3.5, 0 7" fill="#888" />
                    </marker>
                </defs>
                <g id="map-group" transform="translate(0,0) scale(1)">
                    <g id="connections"></g>
                    <g id="rooms"></g>
                </g>
            </svg>
        </div>
        
        <div id="sidebar">
            <h2>Room Editor</h2>
            <div id="no-selection">
                <p>Select a room to edit, or click "Add Room" to create a new one.</p>
                <p>Loaded <span id="loaded-rooms">0</span> rooms and <span id="loaded-objects">0</span> objects.</p>
            </div>
            
            <div id="room-editor" style="display: none;">
                <div class="section">
                    <h3>Basic Information</h3>
                    <label>Room ID:</label>
                    <input type="text" id="room-id" placeholder="unique_room_id">
                    
                    <label>Room Name:</label>
                    <input type="text" id="room-name" placeholder="Room Name">
                    
                    <label>Description:</label>
                    <textarea id="room-description" placeholder="Room description..."></textarea>
                </div>
                
                <div class="section">
                    <h3>Room Flags</h3>
                    <div class="flag-checkbox">
                        <label><input type="checkbox" id="flag-lit"> Lit (has natural light)</label>
                    </div>
                    <div class="flag-checkbox">
                        <label><input type="checkbox" id="flag-death"> Death Room</label>
                    </div>
                    <div class="flag-checkbox">
                        <label><input type="checkbox" id="flag-sacred"> Sacred (no theft)</label>
                    </div>
                    <div class="flag-checkbox">
                        <label><input type="checkbox" id="flag-nopirate"> No Pirates</label>
                    </div>
                    <div class="flag-checkbox">
                        <label><input type="checkbox" id="flag-onwater"> On Water</label>
                    </div>
                </div>
                
                <div class="section">
                    <h3>Connections</h3>
                    <div id="connections-list"></div>
                </div>
                
                <div class="section">
                    <h3>Items in Room</h3>
                    <div id="items-list" class="item-list"></div>
                </div>
                
                <button onclick="updateRoom()">Save Changes</button>
            </div>
        </div>
    </div>

    <script>
        // Global state
        let mapData = {{ map_data | tojson }};
        let selectedRoom = null;
        let isDragging = false;
        let dragStart = {x: 0, y: 0};
        let viewOffset = {x: 0, y: 0};
        let scale = 1;
        let draggedRoom = null;
        
        const canvas = document.getElementById('map-canvas');
        const mapGroup = document.getElementById('map-group');
        const roomsGroup = document.getElementById('rooms');
        const connectionsGroup = document.getElementById('connections');
        
        // Initialize
        window.onload = function() {
            renderMap();
            updateStatus();
            centerView();
        };
        
        function renderMap() {
            // Clear existing elements
            roomsGroup.innerHTML = '';
            connectionsGroup.innerHTML = '';
            
            // Draw connections first (so they appear behind rooms)
            Object.values(mapData.rooms).forEach(room => {
                const startPos = mapData.positions[room.id];
                if (!startPos) return;
                
                Object.entries(room.exits || {}).forEach(([direction, targetId]) => {
                    const endPos = mapData.positions[targetId];
                    if (endPos) {
                        drawConnection(startPos, endPos, direction, room.id, targetId);
                    }
                });
            });
            
            // Draw rooms
            Object.values(mapData.rooms).forEach(room => {
                const pos = mapData.positions[room.id] || {x: 0, y: 0};
                drawRoom(room, pos.x, pos.y);
            });
            
            updateStatus();
        }
        
        function drawRoom(room, x, y) {
            const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
            g.setAttribute('transform', `translate(${x}, ${y})`);
            g.setAttribute('id', `room-${room.id}`);
            g.classList.add('room-group');
            
            const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
            rect.setAttribute('x', -50);
            rect.setAttribute('y', -30);
            rect.setAttribute('width', 100);
            rect.setAttribute('height', 60);
            rect.setAttribute('rx', 5);
            rect.classList.add('room-node');
            
            if (room.id === selectedRoom) {
                rect.classList.add('selected');
            }
            
            rect.addEventListener('click', () => selectRoom(room.id));
            rect.addEventListener('mousedown', (e) => startDragRoom(e, room.id));
            
            const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            text.setAttribute('y', 5);
            text.classList.add('room-label');
            text.textContent = room.name || room.id;
            
            g.appendChild(rect);
            g.appendChild(text);
            roomsGroup.appendChild(g);
        }
        
        function drawConnection(start, end, direction, fromId, toId) {
            const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            line.setAttribute('x1', start.x);
            line.setAttribute('y1', start.y);
            line.setAttribute('x2', end.x);
            line.setAttribute('y2', end.y);
            line.classList.add('connection');
            
            const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            text.setAttribute('x', (start.x + end.x) / 2);
            text.setAttribute('y', (start.y + end.y) / 2 - 5);
            text.classList.add('exit-label');
            text.textContent = direction.substr(0, 2).toUpperCase();
            
            connectionsGroup.appendChild(line);
            connectionsGroup.appendChild(text);
        }
        
        function selectRoom(roomId) {
            selectedRoom = roomId;
            renderMap();
            showRoomEditor();
            loadRoomData(roomId);
            updateStatus();
        }
        
        function showRoomEditor() {
            document.getElementById('no-selection').style.display = 'none';
            document.getElementById('room-editor').style.display = 'block';
        }
        
        function loadRoomData(roomId) {
            const room = mapData.rooms[roomId];
            if (!room) return;
            
            document.getElementById('room-id').value = room.id;
            document.getElementById('room-name').value = room.name;
            document.getElementById('room-description').value = room.description;
            
            // Set flags
            document.getElementById('flag-lit').checked = (room.flags & 0x0001) !== 0;
            document.getElementById('flag-death').checked = (room.flags & 0x0002) !== 0;
            document.getElementById('flag-sacred').checked = (room.flags & 0x0008) !== 0;
            document.getElementById('flag-nopirate').checked = (room.flags & 0x0010) !== 0;
            document.getElementById('flag-onwater').checked = (room.flags & 0x0020) !== 0;
            
            // Load connections
            loadConnections(room);
            
            // Load items
            loadRoomItems(room);
        }
        
        function loadConnections(room) {
            const container = document.getElementById('connections-list');
            container.innerHTML = '';
            
            const directions = ['north', 'south', 'east', 'west', 'northeast', 
                              'northwest', 'southeast', 'southwest', 'up', 'down', 'in', 'out'];
            
            directions.forEach(dir => {
                const targetRoom = room.exits && room.exits[dir];
                if (targetRoom) {
                    const div = document.createElement('div');
                    div.className = 'connection-editor';
                    
                    div.innerHTML = `
                        <label>${dir.toUpperCase()}:</label>
                        <select onchange="updateConnection('${dir}', this.value)">
                            <option value="">-- None --</option>
                            ${Object.values(mapData.rooms).map(r => 
                                `<option value="${r.id}" ${targetRoom === r.id ? 'selected' : ''}>${r.name}</option>`
                            ).join('')}
                        </select>
                        <button onclick="removeConnection('${dir}')" class="danger">X</button>
                    `;
                    
                    container.appendChild(div);
                }
            });
            
            // Add new connection button
            const addDiv = document.createElement('div');
            addDiv.innerHTML = '<button onclick="addConnection()">Add Connection</button>';
            container.appendChild(addDiv);
        }
        
        function loadRoomItems(room) {
            const container = document.getElementById('items-list');
            container.innerHTML = '';
            
            Object.values(mapData.objects).forEach(item => {
                if (item.location === room.id) {
                    const div = document.createElement('div');
                    div.className = 'item';
                    div.innerHTML = `${item.name} (${item.id})`;
                    container.appendChild(div);
                }
            });
        }
        
        function updateRoom() {
            if (!selectedRoom) return;
            
            const room = mapData.rooms[selectedRoom];
            const newId = document.getElementById('room-id').value;
            
            // Update room data
            room.name = document.getElementById('room-name').value;
            room.description = document.getElementById('room-description').value;
            
            // Update flags
            let flags = 0;
            if (document.getElementById('flag-lit').checked) flags |= 0x0001;
            if (document.getElementById('flag-death').checked) flags |= 0x0002;
            if (document.getElementById('flag-sacred').checked) flags |= 0x0008;
            if (document.getElementById('flag-nopirate').checked) flags |= 0x0010;
            if (document.getElementById('flag-onwater').checked) flags |= 0x0020;
            room.flags = flags;
            
            // Handle ID change
            if (newId !== room.id) {
                mapData.rooms[newId] = room;
                delete mapData.rooms[room.id];
                mapData.positions[newId] = mapData.positions[room.id];
                delete mapData.positions[room.id];
                room.id = newId;
                selectedRoom = newId;
            }
            
            saveMapData();
            renderMap();
        }
        
        function updateConnection(direction, targetId) {
            if (!selectedRoom) return;
            const room = mapData.rooms[selectedRoom];
            if (!room.exits) room.exits = {};
            
            if (targetId) {
                room.exits[direction] = targetId;
            } else {
                delete room.exits[direction];
            }
            
            saveMapData();
            renderMap();
        }
        
        function removeConnection(direction) {
            if (!selectedRoom) return;
            const room = mapData.rooms[selectedRoom];
            if (room.exits) {
                delete room.exits[direction];
            }
            saveMapData();
            loadConnections(room);
            renderMap();
        }
        
        function addConnection() {
            const direction = prompt('Enter direction (north, south, east, west, up, down, etc.):');
            if (direction) {
                updateConnection(direction.toLowerCase(), '');
                loadConnections(mapData.rooms[selectedRoom]);
            }
        }
        
        function addRoom() {
            const roomId = prompt('Enter unique room ID:');
            if (!roomId) return;
            
            const room = {
                id: roomId,
                name: 'New Room',
                description: 'Room description here...',
                flags: 0x0001, // Lit by default
                exits: {}
            };
            
            mapData.rooms[roomId] = room;
            
            // Find a good position
            let x = 2500 + Math.random() * 500 - 250;
            let y = 2500 + Math.random() * 500 - 250;
            
            mapData.positions[roomId] = {x, y};
            
            saveMapData();
            renderMap();
            selectRoom(roomId);
        }
        
        function deleteSelected() {
            if (!selectedRoom) return;
            
            if (!confirm(`Delete room "${mapData.rooms[selectedRoom].name}"?`)) return;
            
            // Remove room
            delete mapData.rooms[selectedRoom];
            delete mapData.positions[selectedRoom];
            
            // Remove connections to this room
            Object.values(mapData.rooms).forEach(room => {
                if (room.exits) {
                    Object.keys(room.exits).forEach(dir => {
                        if (room.exits[dir] === selectedRoom) {
                            delete room.exits[dir];
                        }
                    });
                }
            });
            
            selectedRoom = null;
            saveMapData();
            renderMap();
            document.getElementById('room-editor').style.display = 'none';
            document.getElementById('no-selection').style.display = 'block';
        }
        
        function centerView() {
            // Calculate bounds
            let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
            Object.values(mapData.positions).forEach(pos => {
                minX = Math.min(minX, pos.x);
                minY = Math.min(minY, pos.y);
                maxX = Math.max(maxX, pos.x);
                maxY = Math.max(maxY, pos.y);
            });
            
            const centerX = (minX + maxX) / 2;
            const centerY = (minY + maxY) / 2;
            const width = maxX - minX + 200;
            const height = maxY - minY + 200;
            
            const canvasRect = canvas.getBoundingClientRect();
            const scaleX = canvasRect.width / width;
            const scaleY = canvasRect.height / height;
            scale = Math.min(scaleX, scaleY, 1);
            
            viewOffset.x = canvasRect.width / 2 - centerX * scale;
            viewOffset.y = canvasRect.height / 2 - centerY * scale;
            
            updateTransform();
        }
        
        function autoLayout() {
            // Simple force-directed layout
            const iterations = 50;
            const springLength = 200;
            const springStrength = 0.1;
            const repulsion = 10000;
            
            for (let i = 0; i < iterations; i++) {
                const forces = {};
                
                // Initialize forces
                Object.keys(mapData.rooms).forEach(id => {
                    forces[id] = {x: 0, y: 0};
                });
                
                // Spring forces (connections)
                Object.values(mapData.rooms).forEach(room => {
                    const pos1 = mapData.positions[room.id];
                    if (!pos1) return;
                    
                    Object.values(room.exits || {}).forEach(targetId => {
                        const pos2 = mapData.positions[targetId];
                        if (!pos2) return;
                        
                        const dx = pos2.x - pos1.x;
                        const dy = pos2.y - pos1.y;
                        const dist = Math.sqrt(dx * dx + dy * dy);
                        
                        if (dist > 0) {
                            const force = (dist - springLength) * springStrength;
                            forces[room.id].x += (dx / dist) * force;
                            forces[room.id].y += (dy / dist) * force;
                        }
                    });
                });
                
                // Repulsion forces
                const roomIds = Object.keys(mapData.rooms);
                for (let j = 0; j < roomIds.length; j++) {
                    for (let k = j + 1; k < roomIds.length; k++) {
                        const id1 = roomIds[j];
                        const id2 = roomIds[k];
                        const pos1 = mapData.positions[id1];
                        const pos2 = mapData.positions[id2];
                        
                        if (!pos1 || !pos2) continue;
                        
                        const dx = pos2.x - pos1.x;
                        const dy = pos2.y - pos1.y;
                        const dist = Math.sqrt(dx * dx + dy * dy);
                        
                        if (dist > 0 && dist < springLength * 2) {
                            const force = repulsion / (dist * dist);
                            forces[id1].x -= (dx / dist) * force;
                            forces[id1].y -= (dy / dist) * force;
                            forces[id2].x += (dx / dist) * force;
                            forces[id2].y += (dy / dist) * force;
                        }
                    }
                }
                
                // Apply forces
                Object.keys(forces).forEach(id => {
                    if (mapData.positions[id]) {
                        mapData.positions[id].x += forces[id].x;
                        mapData.positions[id].y += forces[id].y;
                    }
                });
            }
            
            saveMapData();
            renderMap();
            centerView();
        }
        
        function saveMap() {
            const blob = new Blob([JSON.stringify(mapData, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'zork_map.json';
            a.click();
            URL.revokeObjectURL(url);
        }
        
        function loadMap() {
            const input = document.createElement('input');
            input.type = 'file';
            input.accept = '.json';
            input.onchange = (e) => {
                const file = e.target.files[0];
                const reader = new FileReader();
                reader.onload = (e) => {
                    try {
                        mapData = JSON.parse(e.target.result);
                        renderMap();
                        updateStatus();
                        alert('Map loaded successfully!');
                    } catch (err) {
                        alert('Error loading map: ' + err.message);
                    }
                };
                reader.readAsText(file);
            };
            input.click();
        }
        
        function reloadFromGame() {
            fetch('/api/reload')
                .then(response => response.json())
                .then(data => {
                    mapData = data;
                    renderMap();
                    updateStatus();
                    alert('Reloaded from game file!');
                });
        }
        
        function searchRooms() {
            const query = document.getElementById('search').value.toLowerCase();
            
            Object.values(mapData.rooms).forEach(room => {
                const element = document.getElementById(`room-${room.id}`);
                if (element) {
                    const rect = element.querySelector('.room-node');
                    if (room.name.toLowerCase().includes(query) || 
                        room.id.toLowerCase().includes(query)) {
                        rect.classList.add('highlighted');
                    } else {
                        rect.classList.remove('highlighted');
                    }
                }
            });
        }
        
        function saveMapData() {
            fetch('/api/map', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(mapData)
            });
        }
        
        function updateStatus() {
            document.getElementById('room-count').textContent = Object.keys(mapData.rooms).length + ' rooms';
            document.getElementById('object-count').textContent = Object.keys(mapData.objects).length + ' objects';
            document.getElementById('loaded-rooms').textContent = Object.keys(mapData.rooms).length;
            document.getElementById('loaded-objects').textContent = Object.keys(mapData.objects).length;
            
            if (selectedRoom) {
                document.getElementById('selected-info').textContent = 'Selected: ' + selectedRoom;
            } else {
                document.getElementById('selected-info').textContent = 'No selection';
            }
        }
        
        // Drag room functionality
        function startDragRoom(e, roomId) {
            if (e.button !== 0) return;
            e.stopPropagation();
            
            draggedRoom = roomId;
            dragStart = {x: e.clientX, y: e.clientY};
            
            document.addEventListener('mousemove', onDragRoom);
            document.addEventListener('mouseup', endDragRoom);
        }
        
        function onDragRoom(e) {
            if (!draggedRoom) return;
            
            const dx = (e.clientX - dragStart.x) / scale;
            const dy = (e.clientY - dragStart.y) / scale;
            
            const pos = mapData.positions[draggedRoom];
            if (pos) {
                pos.x += dx;
                pos.y += dy;
                renderMap();
            }
            
            dragStart = {x: e.clientX, y: e.clientY};
        }
        
        function endDragRoom() {
            draggedRoom = null;
            document.removeEventListener('mousemove', onDragRoom);
            document.removeEventListener('mouseup', endDragRoom);
            saveMapData();
        }
        
        // Pan view functionality
        canvas.addEventListener('mousedown', (e) => {
            if (e.button !== 0) return;
            if (e.target === canvas || e.target.tagName === 'svg') {
                isDragging = true;
                dragStart = {x: e.clientX, y: e.clientY};
                canvas.style.cursor = 'grabbing';
            }
        });
        
        canvas.addEventListener('mousemove', (e) => {
            if (isDragging && !draggedRoom) {
                viewOffset.x += e.clientX - dragStart.x;
                viewOffset.y += e.clientY - dragStart.y;
                dragStart = {x: e.clientX, y: e.clientY};
                updateTransform();
            }
        });
        
        canvas.addEventListener('mouseup', () => {
            isDragging = false;
            canvas.style.cursor = 'grab';
        });
        
        canvas.addEventListener('mouseleave', () => {
            isDragging = false;
            canvas.style.cursor = 'grab';
        });
        
        // Zoom
        canvas.addEventListener('wheel', (e) => {
            e.preventDefault();
            const delta = e.deltaY > 0 ? 0.9 : 1.1;
            scale *= delta;
            scale = Math.max(0.1, Math.min(scale, 3));
            updateTransform();
        });
        
        function updateTransform() {
            mapGroup.setAttribute('transform', 
                `translate(${viewOffset.x}, ${viewOffset.y}) scale(${scale})`);
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    """Serve the main editor interface"""
    return render_template_string(HTML_TEMPLATE, map_data=map_data)

@app.route('/api/map', methods=['GET', 'POST'])
def api_map():
    """Get or update map data"""
    global map_data
    
    if request.method == 'GET':
        return jsonify(map_data)
    else:  # POST
        map_data = request.json
        return jsonify({'status': 'saved'})

@app.route('/api/reload')
def reload_from_game():
    """Reload data from the game file"""
    load_game_data()
    return jsonify(map_data)

if __name__ == '__main__':
    print("Starting Zork Map Editor...")
    print("Loading game data...")
    load_game_data()
    print(f"Loaded {len(map_data['rooms'])} rooms and {len(map_data['objects'])} objects")
    print("\nOpen your browser to: http://localhost:5001")
    print("\nControls:")
    print("- Click and drag rooms to move them")
    print("- Click and drag empty space to pan")
    print("- Scroll to zoom in/out")
    print("- Click a room to edit it")
    app.run(debug=True, port=5001, host='0.0.0.0')
