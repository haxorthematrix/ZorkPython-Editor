# Zork Map Editor

A web-based visual map editor for creating and modifying Zork-style interactive fiction games. Built with Python Flask and JavaScript, this editor provides an intuitive interface for managing game rooms, connections, and items.

![Zork Map Editor](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

### 🗺️ Visual Map Display
- **Interactive node-based map** - Rooms displayed as draggable boxes
- **Connection visualization** - Curved arrows show exits with direction labels
- **Pan and zoom** - Navigate large maps easily with mouse controls
- **Minimap** - Bird's eye view for quick navigation
- **Search functionality** - Find rooms quickly by name or ID with visual highlighting

### ✏️ Room Editing
- **Comprehensive room properties**
  - Edit room ID, name, and description
  - Set room flags (lit, death room, sacred, no pirates, on water)
  - Manage connections to other rooms in all directions
  - Add or remove items from rooms
- **Real-time updates** - See changes reflected immediately on the map

### 📦 Item Management
- **Create and edit items** with full property control
  - Name, description, and detailed examine text
  - Size and treasure point values
  - Multiple flags (takeable, container, treasure, weapon, light source, etc.)
- **Drag-and-drop** - Easily move items between rooms
- **Item browser** - View all items in the game at once

### 🔧 Map Organization Tools
- **Auto-layout** - Force-directed graph algorithm for automatic room arrangement
- **Manual positioning** - Drag rooms to create the perfect layout
- **Connection management** - Add, edit, or remove connections between rooms
- **Bulk operations** - Select multiple rooms for group actions

### 💾 Save/Load System
- **Export to JSON** - Save your map in a portable format
- **Import JSON maps** - Load previously saved maps or share with others
- **Game code generation** - Export to Python code compatible with the Zork engine
- **Auto-save** - Changes are automatically saved to prevent data loss

## Installation

### Prerequisites
- Python 3.8 or higher
- Flask 2.0 or higher
- A modern web browser (Chrome, Firefox, Edge, Safari)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/zork-map-editor.git
cd zork-map-editor
```

2. **Install dependencies**
```bash
pip install flask
```

3. **Ensure your Zork game file is present**
```bash
# The editor expects zork_expanded.py in the same directory
# This file should contain your Room, GameObject, and Direction classes
```

## Usage

### Starting the Editor

1. **Run the editor server**
```bash
python zork_map_editor.py
```

2. **Open your browser**
```
Navigate to: http://localhost:5000
```

### Basic Operations

#### Creating a New Room
1. Click the "Add Room" button in the toolbar
2. Enter a unique room ID when prompted
3. The new room appears on the map
4. Click the room to edit its properties

#### Editing Rooms
1. **Select a room** - Click on any room box on the map
2. **Edit properties** - Use the sidebar to modify:
   - Room ID and display name
   - Full description text
   - Room flags (lighting, special properties)
   - Exit connections to other rooms
3. **Save changes** - Click "Save Changes" to apply

#### Managing Connections
1. Select a room to edit
2. In the Connections section, use dropdowns to set exits
3. Choose target rooms for each direction (N, S, E, W, NE, NW, SE, SW, Up, Down, In, Out)
4. Remove connections with the X button

#### Working with Items
1. **Add items to rooms**
   - Select a room
   - Click "Add Item" in the Items section
   - Choose existing items or create new ones
2. **Edit items**
   - Click on an item in the room's item list
   - Modify properties in the item editor
   - Set flags for special behaviors
3. **Move items**
   - Items can be relocated through the item selector

#### Map Navigation
- **Pan** - Click and drag on empty space
- **Zoom** - Use mouse wheel or trackpad scroll
- **Center view** - Click "Center View" button
- **Search** - Use the search box to find specific rooms

### Keyboard Shortcuts
- `Ctrl/Cmd + S` - Save map to file
- `Ctrl/Cmd + O` - Open map file
- `Delete` - Delete selected room (with confirmation)
- `Escape` - Deselect current room

## File Format

The editor uses a JSON format for saving and loading maps:

```json
{
  "rooms": {
    "room_id": {
      "id": "room_id",
      "name": "Display Name",
      "description": "Room description text",
      "flags": 1,
      "exits": {
        "north": "other_room_id",
        "south": "another_room_id"
      }
    }
  },
  "objects": {
    "object_id": {
      "id": "object_id",
      "name": "Object Name",
      "description": "Short description",
      "examine_text": "Detailed examination text",
      "flags": 3,
      "location": "room_id",
      "size": 1,
      "value": 10
    }
  },
  "positions": {
    "room_id": {"x": 2500, "y": 2500}
  }
}
```

## Customization

### Adding New Room Flags
Edit the room flags section in the HTML to add new checkbox options:

```javascript
// In loadRoomData function
document.getElementById('flag-your-flag').checked = (room.flags & 0x0040) !== 0;
```

### Modifying Visual Style
The editor uses inline CSS that can be customized in the HTML template. Key classes:
- `.room-node` - Room appearance
- `.connection` - Connection line style
- `.room-label` - Room name text

### Extending Item Properties
Add new item properties by modifying the item editor section and update the corresponding save/load functions.

## Troubleshooting

### Common Issues

**"Cannot import ZorkGame"**
- Ensure `zork_expanded.py` is in the same directory as the editor
- Check that the file contains the required classes (Room, GameObject, Direction)

**Map not loading**
- Verify the JSON file format matches the expected structure
- Check browser console for JavaScript errors

**Rooms overlapping**
- Use the Auto Layout feature to redistribute rooms
- Manually drag rooms to better positions

**Changes not saving**
- Ensure the Flask server has write permissions in the directory
- Check browser console for failed API calls

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Roadmap

### Planned Features
- [ ] Actor/NPC editing support
- [ ] Visual themes for different area types
- [ ] Pathfinding visualization between rooms
- [ ] Map statistics and analysis
- [ ] Improved code generation for game export
- [ ] Undo/redo functionality
- [ ] Multi-select for bulk operations
- [ ] Room templates and presets
- [ ] Integration with version control
- [ ] Collaborative editing support

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Original Zork creators: Tim Anderson, Marc Blank, Bruce Daniels, and Dave Lebling
- Infocom for creating the interactive fiction genre
- The Flask team for the excellent web framework
- All contributors to the Python implementation of Zork

## Support

If you encounter any issues or have questions:
1. Check the [Issues](https://github.com/yourusername/zork-map-editor/issues) page
2. Create a new issue with detailed information about your problem
3. Include your Python version, browser, and any error messages

---

Made with ❤️ for the interactive fiction community