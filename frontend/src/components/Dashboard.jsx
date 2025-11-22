import React, { useMemo } from 'react';
import { motion } from 'framer-motion';
import { PieChart, Pie, BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, Cell, ResponsiveContainer } from 'recharts';
import { TrendingUp, DollarSign, ShoppingBag, Activity } from 'lucide-react';
import { getCategoryColor, formatCurrency } from '../utils/helpers';

export default function Dashboard({ transactions = [] }) {
  const analytics = useMemo(() => {
    if (!transactions.length) return null;

    const totalSpent = transactions.reduce((sum, t) => sum + t.amount, 0);
    const totalTransactions = transactions.length;
    
    const categoryTotals = {};
    const categoryCounts = {};
    transactions.forEach(t => {
      const cat = t.prediction?.predicted_category;
      if (cat) {
        categoryTotals[cat] = (categoryTotals[cat] || 0) + t.amount;
        categoryCounts[cat] = (categoryCounts[cat] || 0) + 1;
      }
    });
    
    const categories = Object.keys(categoryTotals);
    const topCategory = Object.entries(categoryTotals).sort((a, b) => b[1] - a[1])[0];
    const avgTransaction = totalSpent / totalTransactions;
    
    return {
      totalSpent,
      totalTransactions,
      categoryCount: categories.length,
      topCategory: topCategory ? { name: topCategory[0], amount: topCategory[1] } : null,
      avgTransaction,
      categoryTotals,
      categoryCounts
    };
  }, [transactions]);

  const pieData = useMemo(() => {
    if (!analytics) return [];
    return Object.entries(analytics.categoryTotals)
      .map(([name, value]) => ({ name, value }))
      .sort((a, b) => b.value - a.value);
  }, [analytics]);

  const barData = useMemo(() => {
    if (!analytics) return [];
    return Object.entries(analytics.categoryTotals)
      .map(([category, amount]) => ({ 
        category: category.length > 10 ? category.substring(0, 10) + '...' : category, 
        amount,
        count: analytics.categoryCounts[category]
      }))
      .sort((a, b) => b.amount - a.amount)
      .slice(0, 8);
  }, [analytics]);

  const dailySpending = useMemo(() => {
    if (!transactions.length) return [];
    
    const daily = {};
    transactions.forEach(t => {
      const date = new Date(t.transaction_date).toLocaleDateString('en-IN', { month: 'short', day: 'numeric' });
      daily[date] = (daily[date] || 0) + t.amount;
    });
    
    return Object.entries(daily)
      .map(([date, amount]) => ({ date, amount }))
      .slice(-10);
  }, [transactions]);

  if (!analytics) {
    return (
      <div className="text-center text-white p-8 glass rounded-xl">
        <p>No transaction data available</p>
      </div>
    );
  }

  const statCards = [
    {
      icon: <DollarSign className="w-8 h-8" />,
      label: 'Total Spent',
      value: formatCurrency(analytics.totalSpent),
      color: 'from-blue-500 to-blue-600',
      iconBg: 'bg-blue-100',
      iconColor: 'text-blue-600',
    },
    {
      icon: <Activity className="w-8 h-8" />,
      label: 'Transactions',
      value: analytics.totalTransactions,
      color: 'from-indigo-500 to-indigo-600',
      iconBg: 'bg-indigo-100',
      iconColor: 'text-indigo-600',
    },
    {
      icon: <ShoppingBag className="w-8 h-8" />,
      label: 'Categories',
      value: analytics.categoryCount,
      color: 'from-emerald-500 to-emerald-600',
      iconBg: 'bg-emerald-100',
      iconColor: 'text-emerald-600',
    },
    {
      icon: <TrendingUp className="w-8 h-8" />,
      label: 'Top Category',
      value: analytics.topCategory?.name || 'N/A',
      subValue: analytics.topCategory ? formatCurrency(analytics.topCategory.amount) : null,
      color: 'from-cyan-500 to-cyan-600',
      iconBg: 'bg-cyan-100',
      iconColor: 'text-cyan-600',
    },
  ];

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4"
      >
        {statCards.map((stat, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
            className="glass rounded-xl p-6 hover:shadow-xl transition-shadow"
          >
            <div className="flex items-center justify-between mb-4">
              <div className={`p-3 rounded-lg ${stat.iconBg}`}>
                <div className={stat.iconColor}>{stat.icon}</div>
              </div>
            </div>
            <div>
              <p className="text-sm text-slate-600 mb-1">{stat.label}</p>
              <p className="text-2xl font-bold text-slate-900">{stat.value}</p>
              {stat.subValue && (
                <p className="text-xs text-slate-500 mt-1">{stat.subValue}</p>
              )}
            </div>
          </motion.div>
        ))}

      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
          className="glass rounded-xl p-6 hover:shadow-xl transition-shadow"
        >
          <h3 className="text-xl font-semibold text-slate-800 mb-4">Spending by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={getCategoryColor(entry.name)} />
                ))}
              </Pie>
              <Tooltip
                formatter={(value) => formatCurrency(value)}
                contentStyle={{
                  backgroundColor: 'rgba(255, 255, 255, 0.9)',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '10px'
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          className="glass rounded-xl p-6 hover:shadow-xl transition-shadow"
        >
          <h3 className="text-xl font-semibold text-slate-800 mb-4">Top Categories</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.2)" />
              <XAxis 
                dataKey="category" 
                stroke="#64748b" 
                tick={{ fill: '#64748b', fontSize: 12 }}
              />
              <YAxis 
                stroke="#64748b" 
                tick={{ fill: '#64748b' }}
                tickFormatter={(value) => `₹${(value / 1000).toFixed(0)}k`}
              />
              <Tooltip
                formatter={(value) => formatCurrency(value)}
                contentStyle={{
                  backgroundColor: 'rgba(255, 255, 255, 0.98)',
                  border: '1px solid #e2e8f0',
                  borderRadius: '8px',
                  padding: '10px',
                  boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
                }}
              />
              <Bar dataKey="amount" fill="#2563eb" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="glass rounded-xl p-6 hover:shadow-xl transition-shadow"
      >
        <h3 className="text-xl font-semibold text-slate-800 mb-4">Daily Spending Trend</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={dailySpending}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.2)" />
            <XAxis 
              dataKey="date" 
              stroke="#64748b" 
              tick={{ fill: '#64748b', fontSize: 12 }}
            />
            <YAxis 
              stroke="#64748b" 
              tick={{ fill: '#64748b' }}
              tickFormatter={(value) => `₹${(value / 1000).toFixed(0)}k`}
            />
            <Tooltip
              formatter={(value) => formatCurrency(value)}
              contentStyle={{
                backgroundColor: 'rgba(255, 255, 255, 0.98)',
                border: '1px solid #e2e8f0',
                borderRadius: '8px',
                padding: '10px',
                boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)'
              }}
            />
            <Line 
              type="monotone" 
              dataKey="amount" 
              stroke="#0066CC" 
              strokeWidth={3}
              dot={{ fill: '#0066CC', r: 5 }}
              activeDot={{ r: 7 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </motion.div>
    </div>
  );
}
