import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Edit, AlertCircle, TrendingUp, Calendar, Tag } from 'lucide-react';
import { formatCurrency, formatDate } from '../utils/helpers';

export default function TransactionList({ transactions, onFeedbackClick, onRefresh, loading }) {
  const [sortBy, setSortBy] = useState('date');
  const [filterCategory, setFilterCategory] = useState('all');
  
  const getMerchantName = (description) => {
    if (!description) return 'Unknown';
    const parts = description.toUpperCase().split(/[-\s]+/);
    return parts.find(p => p.length > 3 && !['UPI', 'PAYTM', 'GPAY', 'PHONEPE'].includes(p)) || 'Unknown';
  };

  const categories = ['all', ...new Set(transactions.map(t => t.prediction?.predicted_category).filter(Boolean))];

  const sortedAndFiltered = transactions
    .filter(t => filterCategory === 'all' || t.prediction?.predicted_category === filterCategory)
    .sort((a, b) => {
      if (sortBy === 'date') {
        return new Date(b.transaction_date) - new Date(a.transaction_date);
      }
      if (sortBy === 'amount') {
        return b.amount - a.amount;
      }
      if (sortBy === 'category') {
        const catA = a.prediction?.predicted_category || '';
        const catB = b.prediction?.predicted_category || '';
        return catA.localeCompare(catB);
      }
      return 0;
    });

  if (loading) {
    return (
      <div className="glass rounded-xl p-8 text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <p className="text-lg text-slate-700 font-semibold">Loading transactions...</p>
      </div>
    );
  }

  if (transactions.length === 0) {
    return (
      <div className="glass rounded-xl p-8 text-center">
        <AlertCircle size={48} className="mx-auto mb-4 text-slate-400" />
        <p className="text-lg text-slate-700 font-semibold">No transactions yet</p>
        <p className="text-sm text-slate-500 mt-2">Upload your first transaction to get started</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="glass rounded-xl p-4 flex flex-wrap gap-4 items-center justify-between">
        <div className="flex items-center gap-2">
          <label className="text-slate-700 text-sm font-medium">Sort by:</label>
                    <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="px-3 py-2 bg-white text-slate-700 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="date">Date</option>
            <option value="amount">Amount</option>
            <option value="category">Category</option>
          </select>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-slate-700 text-sm font-medium">Category:</label>
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="px-3 py-2 bg-white text-slate-700 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          >
            {categories.map(cat => (
              <option key={cat} value={cat}>
                {cat === 'all' ? 'All Categories' : cat}
              </option>
            ))}
          </select>
        </div>

        <button
          onClick={onRefresh}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition flex items-center gap-2 shadow-sm"
        >
          <TrendingUp size={18} />
          Refresh
        </button>
      </div>

      <div className="space-y-3">
        {sortedAndFiltered.map((transaction, index) => (
          <motion.div
            key={transaction.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
            className="glass rounded-xl p-5 hover:shadow-xl transition-shadow border-l-4 border-blue-500"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="mb-3">
                  <h3 className="text-slate-800 font-semibold text-lg">
                    {transaction.raw_description}
                  </h3>
                </div>
                
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
                  <div>
                    <div className="flex items-center gap-1.5 mb-1">
                      <TrendingUp size={14} className="text-slate-500" />
                      <p className="font-medium text-slate-600">Amount</p>
                    </div>
                    <p className="text-slate-900 font-bold text-base">
                      {formatCurrency(transaction.amount, transaction.currency)}
                    </p>
                  </div>
                  
                  <div>
                    <div className="flex items-center gap-1.5 mb-1">
                      <Calendar size={14} className="text-slate-500" />
                      <p className="font-medium text-slate-600">Date</p>
                    </div>
                    <p className="text-slate-800">{formatDate(transaction.transaction_date)}</p>
                  </div>
                  
                  <div>
                    <div className="flex items-center gap-1.5 mb-1">
                      <Tag size={14} className="text-slate-500" />
                      <p className="font-medium text-slate-600">Category</p>
                    </div>
                    <p className="text-slate-900 font-semibold">
                      {transaction.prediction?.predicted_category || 'Uncategorized'}
                    </p>
                  </div>
                </div>

                <div className="mt-2 text-xs text-slate-500">
                  Transaction ID: #{transaction.id}
                </div>

                {transaction.prediction?.explanation && (
                  <div className="mt-3 p-3 bg-blue-50 rounded-lg border border-blue-100">
                    <p className="text-slate-700 text-sm">
                      <span className="font-semibold text-blue-700">AI Insight: </span>
                      {transaction.prediction.explanation}
                    </p>
                  </div>
                )}
              </div>

              <button
                onClick={() => onFeedbackClick(transaction)}
                className="ml-4 p-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm flex items-center gap-2"
                title="Provide feedback"
              >
                <Edit size={18} />
              </button>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
