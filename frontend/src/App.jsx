import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Plus, Activity, BarChart3, List } from 'lucide-react';
import TransactionList from './components/TransactionList';
import Dashboard from './components/Dashboard';
import FeedbackModal from './components/FeedbackModal';
import AddTransactionModal from './components/AddTransactionModal';
import { healthCheck, getTransactions } from './services/api';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedTransaction, setSelectedTransaction] = useState(null);
  const [showFeedbackModal, setShowFeedbackModal] = useState(false);
  const [showAddModal, setShowAddModal] = useState(false);
  const [backendStatus, setBackendStatus] = useState('checking');
  const [showSuccessMessage, setShowSuccessMessage] = useState(false);

  const checkBackend = async () => {
    try {
      const response = await healthCheck();
      if (response.success) {
        setBackendStatus('connected');
      }
    } catch {
      setBackendStatus('disconnected');
    }
  };

  const fetchTransactions = async () => {
    try {
      setLoading(true);
      const response = await getTransactions({ user_id: '1', limit: 100 });
      if (response.success) {
        setTransactions(response.data.transactions);
      }
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkBackend();
    fetchTransactions();
  }, []);

    const handleAddTransaction = (newTransaction) => {
    const transactionWithId = {
      ...newTransaction,
      id: transactions.length + 1,
      created_at: new Date().toISOString()
    };
    setTransactions([transactionWithId, ...transactions]);
    setShowAddModal(false);
  };

  const handleFeedbackClick = (transaction) => {
    setSelectedTransaction(transaction);
    setShowFeedbackModal(true);
  };

  const handleFeedbackSuccess = () => {
    setShowFeedbackModal(false);
    setShowSuccessMessage(true);
    setTimeout(() => setShowSuccessMessage(false), 5000);
    // Refresh transactions to get updated data
    fetchTransactions();
  };

  const handleRefresh = () => {
    fetchTransactions();
  };  const tabs = [
    { id: 'transactions', label: 'Transactions', icon: <List size={20} /> },
    { id: 'dashboard', label: 'Dashboard', icon: <BarChart3 size={20} /> },
  ];

  return (
    <div className="min-h-screen p-4 md:p-8">
      {/* Success Message Toast */}
      {showSuccessMessage && (
        <motion.div
          initial={{ opacity: 0, y: -50 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -50 }}
          className="fixed top-4 right-4 z-50 flex items-start gap-3 bg-white border-l-4 border-green-500 rounded-lg shadow-2xl p-4 max-w-md"
        >
          <div className="flex-shrink-0 w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
            <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div className="flex-1">
            <h3 className="text-green-900 font-semibold text-base mb-1">Feedback Submitted!</h3>
            <p className="text-slate-600 text-sm leading-relaxed">
              Your correction has been recorded and will help improve the AI model. The system automatically retrains after collecting 10 feedback items.
            </p>
          </div>
          <button
            onClick={() => setShowSuccessMessage(false)}
            className="flex-shrink-0 text-slate-400 hover:text-slate-600 transition-colors"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </motion.div>
      )}

      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
            <div>
              <h1 className="text-4xl font-bold text-banking-darkBlue mb-2">
                DhanMitra AI
              </h1>
              <p className="text-slate-600 font-medium">
                Smart Transaction Categorization System
              </p>
            </div>

            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2 px-4 py-2 glass rounded-lg">
                <div className={`w-2 h-2 rounded-full ${
                  backendStatus === 'connected' ? 'bg-banking-success' :
                  backendStatus === 'checking' ? 'bg-banking-warning' :
                  'bg-banking-error'
                } animate-pulse`} />
                <span className="text-slate-700 text-sm font-medium">
                  {backendStatus === 'connected' ? 'AI Connected' :
                   backendStatus === 'checking' ? 'Connecting...' :
                   'AI Offline'}
                </span>
              </div>

              <button
                onClick={() => setShowAddModal(true)}
                className="px-6 py-3 bg-banking-blue text-white rounded-lg font-semibold hover:bg-banking-darkBlue transition flex items-center gap-2 shadow-md"
              >
                <Plus size={20} />
                Add Transaction
              </button>
            </div>
          </div>

          <div className="flex gap-2 glass rounded-xl p-2">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 px-6 py-3 rounded-lg font-medium transition flex items-center justify-center gap-2 ${
                  activeTab === tab.id
                    ? 'bg-banking-blue text-white shadow-md'
                    : 'text-slate-600 hover:bg-slate-100'
                }`}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>
        </motion.div>

        <motion.div
          key={activeTab}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          transition={{ duration: 0.3 }}
        >
          {activeTab === 'transactions' ? (
            <TransactionList
              transactions={transactions}
              onFeedbackClick={handleFeedbackClick}
              onRefresh={handleRefresh}
              loading={loading}
            />
          ) : (
            <Dashboard transactions={transactions} />
          )}
        </motion.div>

        <FeedbackModal
          transaction={selectedTransaction}
          prediction={selectedTransaction?.prediction}
          isOpen={showFeedbackModal}
          onClose={() => setShowFeedbackModal(false)}
          onSuccess={handleFeedbackSuccess}
        />

        <AddTransactionModal
          isOpen={showAddModal}
          onClose={() => setShowAddModal(false)}
          onSuccess={handleAddTransaction}
        />
      </div>
    </div>
  );
}

export default App;
