import { StyleSheet, Text, View, ScrollView, TouchableOpacity } from 'react-native';
import { router } from 'expo-router';
import { AlertTriangle, AlertCircle, Info, Bell, ChevronRight } from 'lucide-react-native';
import { alerts } from '@/mocks/medical-data';
import { useState, useMemo } from 'react';
import type { Alert } from '@/types/medical';

type SeverityFilter = 'all' | 'critical' | 'high' | 'medium' | 'low';

export default function AlertsScreen() {
  const [severityFilter, setSeverityFilter] = useState<SeverityFilter>('all');
  const [showRead, setShowRead] = useState(false);

  const filteredAlerts = useMemo(() => {
    return alerts
      .filter((alert) => {
        const matchesSeverity = severityFilter === 'all' || alert.severity === severityFilter;
        const matchesRead = showRead || !alert.read;
        return matchesSeverity && matchesRead;
      })
      .sort((a, b) => {
        const severityOrder = { critical: 0, high: 1, medium: 2, low: 3 };
        const severityCompare = severityOrder[a.severity] - severityOrder[b.severity];
        if (severityCompare !== 0) return severityCompare;
        return new Date(b.date).getTime() - new Date(a.date).getTime();
      });
  }, [severityFilter, showRead]);

  const getAlertIcon = (type: Alert['type'], severity: Alert['severity']) => {
    const color = getSeverityColor(severity);
    switch (type) {
      case 'lab':
        return <AlertTriangle size={16} color={color} />;
      case 'risk':
        return <AlertCircle size={16} color={color} />;
      case 'follow-up':
        return <Bell size={16} color={color} />;
      default:
        return <Info size={16} color={color} />;
    }
  };

  const getSeverityColor = (severity: Alert['severity']) => {
    switch (severity) {
      case 'critical':
        return '#dc2626';
      case 'high':
        return '#ea580c';
      case 'medium':
        return '#f59e0b';
      case 'low':
        return '#0891b2';
    }
  };

  const getSeverityBgColor = (severity: Alert['severity']) => {
    switch (severity) {
      case 'critical':
        return '#fef2f2';
      case 'high':
        return '#fff7ed';
      case 'medium':
        return '#fffbeb';
      case 'low':
        return '#ecfeff';
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  return (
    <View style={styles.container}>
      <View style={styles.filtersContainer}>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.filters}>
            <TouchableOpacity
              style={[styles.filterButton, severityFilter === 'all' && styles.filterButtonActive]}
              onPress={() => setSeverityFilter('all')}
            >
              <Text style={[styles.filterText, severityFilter === 'all' && styles.filterTextActive]}>
                All ({alerts.length})
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.filterButton, severityFilter === 'critical' && styles.filterButtonActive]}
              onPress={() => setSeverityFilter('critical')}
            >
              <Text style={[styles.filterText, severityFilter === 'critical' && styles.filterTextActive]}>
                Critical ({alerts.filter((a) => a.severity === 'critical').length})
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.filterButton, severityFilter === 'high' && styles.filterButtonActive]}
              onPress={() => setSeverityFilter('high')}
            >
              <Text style={[styles.filterText, severityFilter === 'high' && styles.filterTextActive]}>
                High ({alerts.filter((a) => a.severity === 'high').length})
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.filterButton, severityFilter === 'medium' && styles.filterButtonActive]}
              onPress={() => setSeverityFilter('medium')}
            >
              <Text style={[styles.filterText, severityFilter === 'medium' && styles.filterTextActive]}>
                Medium ({alerts.filter((a) => a.severity === 'medium').length})
              </Text>
            </TouchableOpacity>
          </ScrollView>

          <View style={styles.toggleRow}>
            <TouchableOpacity
              style={[styles.toggleButton, showRead && styles.toggleButtonActive]}
              onPress={() => setShowRead(!showRead)}
            >
              <Text style={[styles.toggleText, showRead && styles.toggleTextActive]}>
                {showRead ? 'Showing all' : 'Unread only'}
              </Text>
            </TouchableOpacity>
          </View>
        </View>

        <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Text style={styles.cardTitle}>Alerts</Text>
            </View>
            {filteredAlerts.length === 0 ? (
              <View style={styles.emptyState}>
                <Bell size={48} color="#cbd5e1" />
                <Text style={styles.emptyText}>No alerts found</Text>
                <Text style={styles.emptySubtext}>You&apos;re all caught up</Text>
              </View>
            ) : (
              filteredAlerts.map((alert) => {
                const sevColor = getSeverityColor(alert.severity);
                const sevBg = getSeverityBgColor(alert.severity);
                return (
                  <TouchableOpacity
                    key={alert.id}
                    style={[styles.docRow, alert.read && styles.alertRead]}
                    onPress={() => router.push(`/patients/${alert.patientId}`)}
                  >
                    <View style={[styles.iconBox, { backgroundColor: sevBg }]}>
                      {getAlertIcon(alert.type, alert.severity)}
                    </View>
                    <View style={styles.alertContent}>
                      <View style={styles.alertTitleRow}>
                        <Text style={styles.docName}>{alert.patientName}</Text>
                        {!alert.read && <View style={styles.unreadDot} />}
                      </View>
                      <Text style={styles.docSub} numberOfLines={1}>{alert.message}</Text>
                      <View style={styles.alertMeta}>
                        <View style={[styles.tag, { backgroundColor: sevColor }]}>
                          <Text style={[styles.tagText, { color: '#fff' }]}>{alert.severity}</Text>
                        </View>
                        <Text style={styles.alertTime}>{formatDate(alert.date)}</Text>
                      </View>
                    </View>
                    <ChevronRight size={18} color="#94a3b8" />
                  </TouchableOpacity>
                );
              })
            )}
          </View>
          <View style={{ height: 20 }} />
        </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#eff6ff' },
  filtersContainer: { paddingBottom: 4 },
  filters: { paddingHorizontal: 12, paddingTop: 12, paddingBottom: 8, gap: 8 },
  filterButton: {
    paddingHorizontal: 16, paddingVertical: 6, borderRadius: 20, backgroundColor: '#fff',
    shadowColor: '#000', shadowOpacity: 0.02, shadowRadius: 2, elevation: 1,
  },
  filterButtonActive: { backgroundColor: '#3b82f6' },
  filterText: { fontSize: 12, fontWeight: '600', color: '#64748b' },
  filterTextActive: { color: '#ffffff' },
  toggleRow: { paddingHorizontal: 12, paddingBottom: 8 },
  toggleButton: {
    alignSelf: 'flex-start', paddingHorizontal: 12, paddingVertical: 4, borderRadius: 8,
    backgroundColor: '#fff', shadowColor: '#000', shadowOpacity: 0.02, shadowRadius: 2, elevation: 1,
  },
  toggleButtonActive: { backgroundColor: '#3b82f6' },
  toggleText: { fontSize: 11, fontWeight: '600', color: '#64748b' },
  toggleTextActive: { color: '#ffffff' },
  scrollView: { flex: 1 },
  card: {
    marginHorizontal: 12,
    backgroundColor: '#fff', borderRadius: 16, padding: 12,
    shadowColor: '#000', shadowOpacity: 0.03, shadowRadius: 4, elevation: 1,
  },
  cardHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  cardTitle: { fontSize: 13, fontWeight: '700', color: '#3b82f6' },
  docRow: {
    flexDirection: 'row', alignItems: 'center', paddingVertical: 10,
    borderBottomWidth: 1, borderBottomColor: '#f8fafc',
  },
  alertRead: { opacity: 0.7 },
  iconBox: { width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center' },
  alertContent: { flex: 1, marginLeft: 10 },
  alertTitleRow: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  docName: { fontSize: 12, fontWeight: '600', color: '#1e293b', flex: 1 },
  docSub: { fontSize: 11, color: '#64748b', marginTop: 2 },
  alertMeta: { flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: 4 },
  tag: { paddingHorizontal: 6, paddingVertical: 2, borderRadius: 4 },
  tagText: { fontSize: 9, fontWeight: '600' },
  alertTime: { fontSize: 10, color: '#94a3b8' },
  unreadDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: '#3b82f6' },
  emptyState: { alignItems: 'center', justifyContent: 'center', paddingVertical: 40 },
  emptyText: { fontSize: 16, fontWeight: '600', color: '#475569', marginTop: 12 },
  emptySubtext: { fontSize: 13, color: '#94a3b8', marginTop: 4 },
});
