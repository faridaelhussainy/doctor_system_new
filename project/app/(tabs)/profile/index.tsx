import { StyleSheet, Text, View, ScrollView, TouchableOpacity } from 'react-native';
import { UserCircle, Shield, Bell, HelpCircle, LogOut, ChevronRight } from 'lucide-react-native';
import { useUser } from '@/contexts/user-context';
import { UserRole } from '@/types/medical';
import { useState } from 'react';

export default function ProfileScreen() {
  const { userName, role, setRole, setUserName, setUserId } = useUser();
  const [showRoleSelector, setShowRoleSelector] = useState(false);

  const roleOptions: { role: UserRole; name: string; description: string }[] = [
    { role: 'doctor', name: 'Doctor', description: 'Full access to all patient data and clinical features' },
    { role: 'nurse', name: 'Nurse', description: 'View patient data and record vitals' },
    { role: 'admin', name: 'Admin', description: 'System administration and user management' },
  ];

  const handleRoleChange = (newRole: UserRole) => {
    setRole(newRole);
    if (newRole === 'doctor') {
      setUserName('Dr. Ahmed Hassan');
      setUserId('d1');
    } else if (newRole === 'nurse') {
      setUserName('Nurse Sana Mahmoud');
      setUserId('n1');
    } else {
      setUserName('Admin Tarek Fathy');
      setUserId('a1');
    }
    setShowRoleSelector(false);
  };

  return (
    <View style={styles.container}>
      <View style={styles.contentContainer}>
        <ScrollView style={styles.scrollView} showsVerticalScrollIndicator={false}>
          <View style={styles.card}>
            <View style={styles.header}>
              <View style={styles.avatarLarge}>
                <UserCircle size={48} color="#3b82f6" />
              </View>
              <Text style={styles.userName}>{userName}</Text>
              <View style={styles.roleBadge}>
                <Text style={styles.roleText}>{role.charAt(0).toUpperCase() + role.slice(1)}</Text>
              </View>
            </View>
          </View>

          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Text style={styles.cardTitle}>Account Settings</Text>
            </View>
            <TouchableOpacity
              style={styles.docRow}
              onPress={() => setShowRoleSelector(!showRoleSelector)}
            >
              <View style={[styles.iconBox, { backgroundColor: '#eff6ff' }]}>
                <Shield size={16} color="#3b82f6" />
              </View>
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={styles.docName}>Role & Permissions</Text>
                <Text style={styles.docSub}>Current: {role}</Text>
              </View>
              <ChevronRight size={18} color="#94a3b8" />
            </TouchableOpacity>

            {showRoleSelector && (
              <View style={styles.roleSelector}>
                {roleOptions.map((option) => (
                  <TouchableOpacity
                    key={option.role}
                    style={[styles.roleOption, role === option.role && styles.roleOptionActive]}
                    onPress={() => handleRoleChange(option.role)}
                  >
                    <View style={styles.roleOptionContent}>
                      <Text style={styles.roleOptionName}>{option.name}</Text>
                      <Text style={styles.roleOptionDescription}>{option.description}</Text>
                    </View>
                    {role === option.role && (
                      <View style={styles.roleCheckmark}>
                        <Text style={styles.checkmarkText}>✓</Text>
                      </View>
                    )}
                  </TouchableOpacity>
                ))}
              </View>
            )}

            <TouchableOpacity style={styles.docRow}>
              <View style={[styles.iconBox, { backgroundColor: '#eff6ff' }]}>
                <Bell size={16} color="#3b82f6" />
              </View>
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={styles.docName}>Notifications</Text>
                <Text style={styles.docSub}>Manage alert preferences</Text>
              </View>
              <ChevronRight size={18} color="#94a3b8" />
            </TouchableOpacity>
          </View>

          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Text style={styles.cardTitle}>Support</Text>
            </View>
            <TouchableOpacity style={styles.docRow}>
              <View style={[styles.iconBox, { backgroundColor: '#f1f5f9' }]}>
                <HelpCircle size={16} color="#64748b" />
              </View>
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={styles.docName}>Help & Documentation</Text>
                <Text style={styles.docSub}>User guides and FAQs</Text>
              </View>
              <ChevronRight size={18} color="#94a3b8" />
            </TouchableOpacity>
          </View>

          <View style={styles.card}>
            <TouchableOpacity style={[styles.docRow, { borderBottomWidth: 0 }]}>
              <View style={[styles.iconBox, { backgroundColor: '#fee2e2' }]}>
                <LogOut size={16} color="#dc2626" />
              </View>
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={[styles.docName, { color: '#dc2626' }]}>Log Out</Text>
              </View>
              <ChevronRight size={18} color="#94a3b8" />
            </TouchableOpacity>
          </View>

          <View style={styles.footer}>
            <Text style={styles.footerText}>Clinical Management System</Text>
            <Text style={styles.footerVersion}>Version 1.0.0</Text>
          </View>

          <View style={{ height: 40 }} />
        </ScrollView>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#eff6ff' },
  contentContainer: { flex: 1, padding: 12, gap: 12 },
  scrollView: { flex: 1 },
  card: {
    marginBottom: 12,
    backgroundColor: '#fff', borderRadius: 16, padding: 12,
    shadowColor: '#000', shadowOpacity: 0.03, shadowRadius: 4, elevation: 1,
  },
  cardHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 },
  cardTitle: { fontSize: 13, fontWeight: '700', color: '#3b82f6' },
  header: { paddingVertical: 16, alignItems: 'center' },
  avatarLarge: {
    width: 72, height: 72, borderRadius: 36, backgroundColor: '#eff6ff',
    alignItems: 'center', justifyContent: 'center', marginBottom: 10,
  },
  userName: { fontSize: 18, fontWeight: '700', color: '#1e293b', marginBottom: 6 },
  roleBadge: { paddingHorizontal: 12, paddingVertical: 4, borderRadius: 20, backgroundColor: '#eff6ff' },
  roleText: { fontSize: 12, fontWeight: '700', color: '#3b82f6' },
  docRow: {
    flexDirection: 'row', alignItems: 'center', paddingVertical: 10,
    borderBottomWidth: 1, borderBottomColor: '#f8fafc',
  },
  iconBox: { width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center' },
  docName: { fontSize: 12, fontWeight: '600', color: '#1e293b' },
  docSub: { fontSize: 11, color: '#64748b', marginTop: 2 },
  roleSelector: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 10,
    marginBottom: 12,
    gap: 8,
    shadowColor: "#000", shadowOpacity: 0.03, shadowRadius: 4, elevation: 1,
  },
  roleOption: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 10,
    borderRadius: 12,
    backgroundColor: '#eff6ff',
    gap: 12,
  },
  roleOptionActive: {
    backgroundColor: '#fff',
    borderWidth: 2,
    borderColor: '#3b82f6',
  },
  roleOptionContent: {
    flex: 1,
  },
  roleOptionName: {
    fontSize: 13,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 2,
  },
  roleOptionDescription: {
    fontSize: 11,
    color: '#64748b',
    fontWeight: '500',
  },
  roleCheckmark: {
    width: 20,
    height: 20,
    borderRadius: 10,
    backgroundColor: '#3b82f6',
    alignItems: 'center',
    justifyContent: 'center',
  },
  checkmarkText: {
    fontSize: 12,
    color: '#ffffff',
    fontWeight: '700',
  },
  footer: {
    alignItems: 'center',
    paddingBottom: 20,
  },
  footerText: {
    fontSize: 12,
    color: '#64748b',
    fontWeight: '500',
    marginBottom: 2,
  },
  footerVersion: {
    fontSize: 11,
    color: '#94a3b8',
    fontWeight: '500',
  },
});
