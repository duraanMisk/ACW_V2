/**
 * Application footer component
 */

export function Footer() {
  return (
    <footer className="bg-white border-t border-gray-200 mt-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="text-sm text-gray-500">
            <p>
              ACW v2 - AI-Powered CFD Optimization Agent
            </p>
            <p className="text-xs mt-1">
              Powered by AWS Bedrock (Claude 3.7 Sonnet) + LangGraph
            </p>
          </div>

          <div className="flex items-center gap-6 text-sm text-gray-500">
            <a
              href="http://localhost:8000/health"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-gray-900 transition"
            >
              API Health
            </a>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-gray-900 transition"
            >
              Documentation
            </a>
          </div>
        </div>

        <div className="mt-4 pt-4 border-t border-gray-100 text-center text-xs text-gray-400">
          Built with React + TypeScript + Tailwind CSS
        </div>
      </div>
    </footer>
  );
}
