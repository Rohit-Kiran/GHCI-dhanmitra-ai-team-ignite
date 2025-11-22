import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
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
  Activity,
  Bell,
  Settings,
  User,
  Menu,
  Search
} from 'lucide-react';
import { healthCheck, getTransactions } from '../services/api';

export default function HomePage() {
  const navigate = useNavigate();
  const [showBalance, setShowBalance] = useState(true);
  const [stats, setStats] = useState({
    totalBalance: 0,
    totalSpent: 0,
    transactionCount: 0
  });

  useEffect(() => {
    const checkBackendAndLoadData = async () => {
      try {
        const healthResponse = await healthCheck();
        if (healthResponse.success) {
          // Load transaction data for stats
          const transResponse = await getTransactions({ limit: 100 });
          if (transResponse.success) {
            const transactions = transResponse.data.transactions;
            const totalSpent = transactions.reduce((sum, t) => sum + t.amount, 0);
            setStats({
              totalBalance: 125000.50, // Reduced balance for demo
              totalSpent: totalSpent,
              transactionCount: transactions.length
            });
          }
        }
      } catch (error) {
        console.error('Failed to load stats:', error);
        // Set default stats even if API fails
        setStats({
          totalBalance: 125000.50,
          totalSpent: 0,
          transactionCount: 0
        });
      }
    };
    
    checkBackendAndLoadData();
  }, []);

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
        className="bg-gradient-to-r from-blue-700 via-blue-600 to-blue-700 shadow-lg"
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-white rounded-xl flex items-center justify-center shadow-lg">
                <Activity className="text-blue-600" size={28} />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">Dhan Bank</h1>
                <p className="text-xs text-blue-100">Your trusted banking partner</p>
              </div>
            </div>
            
            <div className="flex items-center gap-3">
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
                <Search className="text-white" size={20} />
              </button>
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors relative">
                <Bell className="text-white" size={20} />
                <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
              </button>
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
                <Settings className="text-white" size={20} />
              </button>
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
                <User className="text-white" size={20} />
              </button>
              <button className="p-2 hover:bg-white/10 rounded-lg transition-colors">
                <Menu className="text-white" size={20} />
              </button>
              
              <div className="h-8 w-px bg-white/20 mx-2"></div>
              
              <button
                onClick={() => navigate('/transactions')}
                className="px-5 py-2.5 bg-white text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-semibold text-sm flex items-center gap-2 shadow-md"
              >
                Transactions
                <ArrowRight size={16} />
              </button>
            </div>
          </div>
        </div>
      </motion.header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Balance Card with Card Image */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-gradient-to-br from-blue-700 via-blue-800 to-blue-900 rounded-3xl p-8 shadow-2xl mb-8 relative overflow-hidden border-2 border-blue-600"
        >
          {/* Card chip and design elements */}
          <div className="absolute top-8 right-8 w-16 h-16 bg-gradient-to-br from-yellow-400 to-yellow-600 rounded-lg opacity-80" />
          <div className="absolute top-10 right-10 w-12 h-12 bg-gradient-to-br from-yellow-300 to-yellow-500 rounded-lg" />
          
          <div className="absolute bottom-0 right-0 w-96 h-96 bg-gradient-to-br from-blue-400/10 to-blue-200/10 rounded-full -mr-48 -mb-48" />
          
          <div className="relative z-10">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2 text-slate-300">
                <Wallet size={24} />
                <span className="text-base font-semibold">Dhan Bank Platinum</span>
              </div>
              <button
                onClick={() => setShowBalance(!showBalance)}
                className="p-2 hover:bg-white/10 rounded-full transition-colors"
              >
                {showBalance ? <Eye className="text-white" size={22} /> : <EyeOff className="text-white" size={22} />}
              </button>
            </div>
            
            <div className="mb-8">
              <p className="text-slate-400 text-sm mb-2 font-medium">Available Balance</p>
              <h2 className="text-6xl font-bold text-white mb-1">
                {showBalance ? `₹${stats.totalBalance.toLocaleString('en-IN', { minimumFractionDigits: 2 })}` : '₹••••••••'}
              </h2>
            </div>

            <div className="grid grid-cols-2 gap-6 mb-6">
              <div className="bg-white/5 backdrop-blur-sm rounded-xl p-5 border border-white/10">
                <p className="text-slate-400 text-sm mb-2 font-medium">Total Spent</p>
                <p className="text-white text-3xl font-bold">₹{stats.totalSpent.toLocaleString('en-IN')}</p>
              </div>
              <div className="bg-white/5 backdrop-blur-sm rounded-xl p-5 border border-white/10">
                <p className="text-slate-400 text-sm mb-2 font-medium">Transactions</p>
                <p className="text-white text-3xl font-bold">{stats.transactionCount}</p>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-400 text-xs mb-1">Card Number</p>
                <p className="text-white font-mono text-lg tracking-wider">•••• •••• •••• 4829</p>
              </div>
              <div className="text-right">
                <p className="text-slate-400 text-xs mb-1">Valid Thru</p>
                <p className="text-white font-mono text-lg">12/27</p>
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
          <h3 className="text-2xl font-bold text-slate-800 mb-5">Quick Actions</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {quickActions.map((action, index) => (
              <motion.button
                key={action.label}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.3 + index * 0.05 }}
                onClick={() => navigate(action.route)}
                className="bg-white rounded-2xl p-7 shadow-lg border-2 border-slate-200 hover:border-blue-300 hover:shadow-2xl transition-all hover:-translate-y-1 group"
              >
                <div className={`${action.color} w-16 h-16 rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform shadow-md`}>
                  <action.icon className="text-white" size={30} />
                </div>
                <p className="text-slate-800 font-bold text-base">{action.label}</p>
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
          <h3 className="text-2xl font-bold text-slate-800 mb-5">Banking Services</h3>
          <div className="grid md:grid-cols-2 gap-5">
            {services.map((service, index) => (
              <motion.div
                key={service.title}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + index * 0.1 }}
                className="bg-white rounded-xl p-7 shadow-lg border-2 border-slate-200 hover:border-blue-300 hover:shadow-2xl transition-all cursor-pointer group"
              >
                <div className="flex items-center gap-5">
                  <div className={`${service.color} bg-opacity-10 w-16 h-16 rounded-xl flex items-center justify-center group-hover:scale-110 transition-transform border-2 border-current border-opacity-20`}>
                    <service.icon className={service.color} size={28} />
                  </div>
                  <div className="flex-1">
                    <h4 className="text-slate-900 font-bold text-lg mb-1">{service.title}</h4>
                    <p className="text-slate-600 text-sm font-medium">{service.desc}</p>
                  </div>
                  <ArrowRight className="text-slate-400 ml-auto group-hover:translate-x-2 group-hover:text-blue-600 transition-all" size={22} />
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
