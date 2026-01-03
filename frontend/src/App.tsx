/**
 * Main application component
 */

import { OptimizationProvider } from './context/OptimizationContext';
import { ErrorBoundary } from './components/Layout/ErrorBoundary';
import { Header } from './components/Layout/Header';
import { Footer } from './components/Layout/Footer';
import { OptimizationControl } from './components/OptimizationControl/OptimizationControl';
import { ProgressDisplay } from './components/ProgressDisplay/ProgressDisplay';
import { VisualizationPanel } from './components/VisualizationPanel/VisualizationPanel';
import { ResultsViewer } from './components/ResultsViewer/ResultsViewer';

function App() {
  return (
    <ErrorBoundary>
      <OptimizationProvider>
        <div className="min-h-screen bg-gray-50 flex flex-col">
          <Header />

          <main className="flex-1">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
              {/* Control Panel Row */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
                <OptimizationControl />
                <ProgressDisplay />
              </div>

              {/* Visualization Row */}
              <div className="mb-6">
                <VisualizationPanel />
              </div>

              {/* Results Row */}
              <ResultsViewer />
            </div>
          </main>

          <Footer />
        </div>
      </OptimizationProvider>
    </ErrorBoundary>
  );
}

export default App;
