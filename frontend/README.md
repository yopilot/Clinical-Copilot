# Frontend Setup Instructions

## Prerequisites

- Node.js 14 or higher
- npm or yarn

## Installation

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

## Development

1. **Start development server**
   ```bash
   npm start
   ```
   The app will open at http://localhost:3000

2. **Build for production**
   ```bash
   npm run build
   ```

## Features

### Cohort View
- Interactive scatter plot of all patients
- Filter by patient archetype
- Risk score vs risk trend visualization
- Click patients to view details

### Patient Detail View
- 90-day risk forecast chart
- Historical vitals visualization
- Real-time intervention simulation
- AI-powered intervention suggestions

## Configuration

The frontend is configured to connect to the backend at `http://localhost:8000` by default.

To change this, modify the `API_BASE_URL` in `src/services/api.js`.

## Troubleshooting

### Common Issues

1. **Cannot connect to backend**
   - Ensure backend server is running
   - Check API URL in api.js
   - Verify CORS settings

2. **Charts not rendering**
   - Check browser console for errors
   - Ensure plotly.js is properly installed
   - Verify data format from API

3. **Build errors**
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

### Browser Compatibility

Tested on:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development Notes

### Key Components

- `CohortView.js` - Main dashboard with patient scatter plot
- `PatientDetailView.js` - Individual patient analysis
- `api.js` - API communication layer

### Styling

- Uses Tailwind CSS for styling
- Custom CSS in App.css for specific components
- Responsive design for mobile/tablet

### Data Flow

1. App loads and checks API connection
2. CohortView fetches all patients
3. User clicks patient → PatientDetailView loads
4. Intervention changes trigger API calls
5. Charts update in real-time
