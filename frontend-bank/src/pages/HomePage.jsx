import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { 
  CreditCard, 
  TrendingUp, 
  Send, 
  Receipt, 
  Smartphone, 
  Shield, 
  Eye, 
  EyeOff,
  ArrowRight,
  Wallet,
  PieChart,
  Activity
} from 'lucide-react';
import { healthCheck, getTransactions } from '../services/api';

export default function HomePage() {
  const navigate = useNavigate();
  const [showBalance, setShowBalance] = useState(true);
  const [backendStatus, setBackendStatus] = useState('checking');
  const [stats, setStats] = useState({
    totalBalance: 0,
    totalSpent: 0,
    transactionCount: 0
  });

  useEffect(() => {
    checkBackendAndLoadData();
  }, []);

  const checkBackendAndLoadData = async () => {
    try {
      const healthResponse = await healthCheck();
      if (healthResponse.success) {
        setBackendStatus('connected');
        
        // Load transaction data for stats
        const transResponse = await getTransactions({ user_id: '1', limit: 100 });
        if (transResponse.success) {
          const transactions = transResponse.data.transactions;
          const totalSpent = transactions.reduce((sum, t) => sum + t.amount, 0);
          setStats({
            totalBalance: 2450000.50, // Mock balance
            totalSpent: totalSpent,
            transactionCount: transactions.length
          });
        }
      }
    } catch (error) {
      setBackendStatus('disconnected');
    }
  };

  const quickActions = [
    { icon: Send, label: 'Send Money', color: 'bg-blue-500', route: '/transactions' },
    { icon: Receipt, label: 'Pay Bills', color: 'bg-green-500', route: '/transactions' },
    { icon: Smartphone, label: 'Recharge', color: 'bg-purple-500', route: '/transactions' },
    { icon: CreditCard, label: 'Cards', color: 'bg-orange-500', route: '/transactions' },
  ];

  const services = [
    { icon: TrendingUp, title: 'Investments', desc: 'Grow your wealth', color: 'text-blue-600' },
    { icon: Shield, title: 'Insurance', desc: 'Protect what matters', color: 'text-green-600' },
    { icon: Wallet, title: 'Loans', desc: 'Quick approvals', color: 'text-purple-600' },
    { icon: PieChart, title: 'Analytics', desc: 'Track spending', color: 'text-orange-600' },
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-slate-100">
      {/* Header */}
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="bg-white shadow-sm border-b border-slate-200"
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-blue-700 rounded-lg flex items-center justify-center shadow-lg">
                <Activity className="text-white" size={24} />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-900">Dhan Bank</h1>
                <p className="text-xs text-slate-500">Your trusted banking partner</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium ${
                backendStatus === 'connected' 
                  ? 'bg-green-100 text-green-700' 
                  : 'bg-red-100 text-red-700'
              }`}>
                <div className={`w-2 h-2 rounded-full ${
                  backendStatus === 'connected' ? 'bg-green-500' : 'bg-red-500'
                }`} />
                {backendStatus === 'connected' ? 'Connected' : 'Offline'}
              </div>
              
              <button
                onClick={() => navigate('/transactions')}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium text-sm flex items-center gap-2"
              >
                Transactions
                <ArrowRight size={16} />
              </button>
            </div>
          </div>
        </div>
      </motion.header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Balance Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-gradient-to-br from-blue-600 via-blue-700 to-blue-800 rounded-3xl p-8 shadow-2xl mb-8 relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-64 h-64 bg-white opacity-5 rounded-full -mr-32 -mt-32" />
          <div className="absolute bottom-0 left-0 w-48 h-48 bg-white opacity-5 rounded-full -ml-24 -mb-24" />
          
          <div className="relative z-10">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2 text-blue-100">
                <Wallet size={20} />
                <span className="text-sm font-medium">Total Balance</span>
              </div>
              <button
                onClick={() => setShowBalance(!showBalance)}
                className="p-2 hover:bg-white/10 rounded-full transition-colors"
              >
                {showBalance ? <Eye className="text-white" size={20} /> : <EyeOff className="text-white" size={20} />}
              </button>
            </div>
            
            <div className="mb-8">
              <h2 className="text-5xl font-bold text-white mb-2">
                {showBalance ? `₹${stats.totalBalance.toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : '₹••••••••'}
              </h2>
              <p className="text-blue-200 text-sm">Available Balance</p>
            </div>

            <div className="grid grid-cols-2 gap-6">
              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
                <p className="text-blue-200 text-sm mb-1">Total Spent</p>
                <p className="text-white text-2xl font-bold">₹{stats.totalSpent.toLocaleString('en-IN')}</p>
              </div>
              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4">
                <p className="text-blue-200 text-sm mb-1">Transactions</p>
                <p className="text-white text-2xl font-bold">{stats.transactionCount}</p>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Quick Actions */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-8"
        >
          <h3 className="text-xl font-bold text-slate-800 mb-4">Quick Actions</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {quickActions.map((action, index) => (
              <motion.button
                key={action.label}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.3 + index * 0.05 }}
                onClick={() => navigate(action.route)}
                className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-all hover:-translate-y-1 group"
              >
                <div className={`${action.color} w-14 h-14 rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <action.icon className="text-white" size={28} />
                </div>
                <p className="text-slate-800 font-semibold text-sm">{action.label}</p>
              </motion.button>
            ))}
          </div>
        </motion.div>

        {/* Services */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <h3 className="text-xl font-bold text-slate-800 mb-4">Banking Services</h3>
          <div className="grid md:grid-cols-2 gap-4">
            {services.map((service, index) => (
              <motion.div
                key={service.title}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + index * 0.1 }}
                className="bg-white rounded-xl p-6 shadow-md hover:shadow-lg transition-shadow cursor-pointer group"
              >
                <div className="flex items-center gap-4">
                  <div className={`${service.color} bg-opacity-10 w-12 h-12 rounded-lg flex items-center justify-center group-hover:scale-110 transition-transform`}>
                    <service.icon className={service.color} size={24} />
                  </div>
                  <div>
                    <h4 className="text-slate-900 font-semibold mb-1">{service.title}</h4>
                    <p className="text-slate-500 text-sm">{service.desc}</p>
                  </div>
                  <ArrowRight className="text-slate-400 ml-auto group-hover:translate-x-1 transition-transform" size={20} />
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
