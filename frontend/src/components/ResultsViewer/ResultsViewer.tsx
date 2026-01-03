/**
 * Results viewer container component
 */

import { BestDesignCard } from './BestDesignCard';
import { HistoryTable } from './HistoryTable';

export function ResultsViewer() {
  return (
    <div className="space-y-6">
      <BestDesignCard />
      <HistoryTable />
    </div>
  );
}
