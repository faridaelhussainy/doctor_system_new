import { StyleSheet, Text, View, TouchableOpacity, ScrollView, Image, ActivityIndicator, Alert } from "react-native";
import { Stack } from "expo-router";
import { useState, useMemo, useEffect } from "react";
import * as ImagePicker from 'expo-image-picker';
import { Search, X, Check, Zap, RotateCcw, FileText, Bell, AlertTriangle } from "lucide-react-native";
import { FontAwesome5 } from '@expo/vector-icons';
import { scanDocumentWithPaddle, type ScanResult } from "@/services/ocr-service";

type RiskLevel = 'High' | 'Medium' | 'Low';

interface CDSSNotification {
  id: string;
  patientName: string;
  patientId: string;
  findings: string;
  risk: string;
  level: RiskLevel;
  confidence: string;
  action: string;
  timestamp: string;
}


type AiModel = 'complications' | 'prognosis' | 'stage';

export default function AiAssistantScreen() {
  const [image, setImage] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [selectedModel, setSelectedModel] = useState<AiModel>('complications');

  const [notifications, setNotifications] = useState<CDSSNotification[]>([]);
  const MAX_NOTIFICATIONS = 5; // Limit to 5 most recent notifications

  // --- Persistence Integration ---
  const fetchNotifications = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/ai-notifications/');
      if (response.ok) {
        const data = await response.json();
        // Limit to MAX_NOTIFICATIONS
        setNotifications(data.slice(0, MAX_NOTIFICATIONS));
      }
    } catch (error) {
      console.error("Failed to fetch notifications:", error);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, []);

  // Clear all notifications
  const clearAllNotifications = () => {
    setNotifications([]);
  };


  const pickImage = async (useCamera: boolean) => {
    try {
      let result;
      if (useCamera) {
        const perm = await ImagePicker.requestCameraPermissionsAsync();
        if (!perm.granted) {
          Alert.alert("Permission Required", "Camera permission is needed to scan documents.");
          return;
        }
        result = await ImagePicker.launchCameraAsync({
          mediaTypes: ImagePicker.MediaTypeOptions.Images,
          quality: 0.8,
          allowsEditing: true,
        });
      } else {
        result = await ImagePicker.launchImageLibraryAsync({
          mediaTypes: ImagePicker.MediaTypeOptions.Images,
          quality: 0.8,
          allowsEditing: true,
        });
      }

      if (!result.canceled) {
        setImage(result.assets[0].uri);
        setResult(null);
      }
    } catch {
      Alert.alert("Error", "Failed to pick image");
    }
  };

  const handleScan = async () => {
    if (!image) return;
    setLoading(true);
    try {
      const data = await scanDocumentWithPaddle(image);
      setResult(data);

      // Trigger CDSS Notification using the backend's saved result
      const newNotification: CDSSNotification = {
        id: (data as any).notificationId || `notif-${Date.now()}`,
        patientName: 'Ahmed Mahmoud',
        patientId: 'P-9921',
        findings: Object.entries(data.structured).map(([k, v]) => {
          if (typeof v === 'object' && v !== null && 'value' in v) {
            return `${k}: ${v.value}`;
          }
          return `${k}: ${v}`;
        }).join(', '),
        risk: data.aiAnalysis?.risk || 'Scan Complete',
        level: (data.aiAnalysis?.level as RiskLevel) || 'Low',
        confidence: `${Math.round(data.confidence * 100)}%`,
        action: data.aiAnalysis?.action || 'Review findings',
        timestamp: 'Just now'
      };
      // Add new notification and keep only the most recent MAX_NOTIFICATIONS
      setNotifications(prev => [newNotification, ...prev].slice(0, MAX_NOTIFICATIONS));
    } catch (err: any) {
      console.error("Scan Error Details:", err);
      Alert.alert("Scan Failed", err.message || "Could not connect to OCR service.");
    } finally {
      setLoading(false);
    }
  };

  const clear = () => {
    setImage(null);
    setResult(null);
  };



  return (
    <View style={styles.container}>
      <Stack.Screen options={{ headerShown: false }} />

      <ScrollView contentContainerStyle={styles.scroll}>
        <View style={styles.pageHeader}>
          <View>
            <Text style={styles.pageTitle}>Clinical Decision Support</Text>
            <Text style={styles.pageSubtitle}>AI-Powered Assistant</Text>
          </View>
          <View style={styles.aiBadge}>
            <Zap size={14} color="#fff" />
            <Text style={styles.aiBadgeText}>CDSS Active</Text>
          </View>
        </View>

        {/* CDSS NOTIFICATIONS PANEL */}
        <View style={styles.notificationSection}>
          <View style={styles.sectionHeader}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Bell size={18} color="#3b82f6" />
              <Text style={styles.sectionTitle}>Real-time CDSS Alerts</Text>
              {notifications.length > 0 && (
                <View style={styles.alertCount}><Text style={styles.alertCountText}>{notifications.length}</Text></View>
              )}
            </View>
            {notifications.length > 0 && (
              <TouchableOpacity onPress={clearAllNotifications} style={styles.clearAllBtn}>
                <X size={14} color="#64748b" />
                <Text style={styles.clearAllText}>Clear All</Text>
              </TouchableOpacity>
            )}
          </View>

          {notifications.length === 0 ? (
            <View style={styles.emptyNotifications}>
              <Text style={styles.emptyNotifText}>Scan a document to receive AI recommendations</Text>
            </View>
          ) : (
            <View style={styles.notifList}>
              {notifications.map(notif => (
                <View key={notif.id} style={[styles.notifCard, styles[`notifBorder${notif.level}`]]}>
                  <View style={styles.notifHeader}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                      <FontAwesome5
                        name={notif.level === 'High' ? "exclamation-circle" : notif.level === 'Medium' ? "exclamation-triangle" : "info-circle"}
                        size={14}
                        color={notif.level === 'High' ? "#ef4444" : notif.level === 'Medium' ? "#f59e0b" : "#10b981"}
                      />
                      <Text style={[styles.notifRisk, styles[`notifText${notif.level}`]]}>{notif.risk}</Text>
                    </View>
                    <View style={[styles.notifBadge, styles[`notifBadge${notif.level}`]]}>
                      <Text style={[styles.notifBadgeText, styles[`notifBadgeText${notif.level}`]]}>{notif.level} ({notif.confidence})</Text>
                    </View>
                  </View>

                  <View style={styles.notifBody}>
                    <View style={styles.notifRow}>
                      <Text style={styles.notifLabel}>Patient:</Text>
                      <Text style={styles.notifValue}>{notif.patientName} ({notif.patientId})</Text>
                    </View>
                    <View style={styles.notifRow}>
                      <Text style={styles.notifLabel}>Findings:</Text>
                      <Text style={styles.notifValue}>{notif.findings}</Text>
                    </View>
                    <View style={styles.notifRow}>
                      <Text style={styles.notifLabel}>Action:</Text>
                      <Text style={[styles.notifValue, { fontWeight: '700', color: '#1e293b' }]}>{notif.action}</Text>
                    </View>
                  </View>

                  <View style={styles.notifFooter}>
                    <Text style={styles.notifTime}>{notif.timestamp}</Text>
                    <TouchableOpacity style={styles.notifReviewBtn}>
                      <Text style={styles.notifReviewText}>Full Review</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              ))}
            </View>
          )}
        </View>

        {/* OCR UPLOAD AREA */}
        {!image ? (
          <View style={styles.uploadCard}>
            <View style={styles.emptyState}>
              <View style={styles.iconCircle}>
                <FontAwesome5 name="file-medical" size={32} color="#3b82f6" />
              </View>
              <Text style={styles.emptyTitle}>Upload Medical Document</Text>

              <Text style={styles.emptyDesc}>
                Drag & drop or select a document to extract features for the AI models.
              </Text>

              <View style={styles.btnRow}>
                <TouchableOpacity style={styles.actionBtn} onPress={() => pickImage(true)}>
                  <FontAwesome5 name="camera" size={16} color="#fff" />
                  <Text style={styles.btnText}>Camera</Text>
                </TouchableOpacity>
                <TouchableOpacity style={[styles.actionBtn, styles.btnSecondary]} onPress={() => pickImage(false)}>
                  <FileText size={20} color="#334155" />
                  <Text style={[styles.btnText, styles.textDark]}>Gallery</Text>
                </TouchableOpacity>
              </View>
            </View>
          </View>
        ) : (
          <View style={styles.workspaceContainer}>
            {/* Input Image Preview */}
            <View style={styles.previewCard}>
              <View style={styles.previewContainer}>
                <Image source={{ uri: image }} style={styles.previewImage} resizeMode="contain" />
                {loading ? (
                  <View style={styles.loadingOverlay}>
                    <ActivityIndicator size="large" color="#3b82f6" />
                    <Text style={styles.loadingText}>Extracting Features...</Text>
                  </View>
                ) : !result ? (
                  <TouchableOpacity style={styles.analyzeBtn} onPress={handleScan}>
                    <FontAwesome5 name="microscope" size={16} color="#fff" />
                    <Text style={styles.btnText}>Start AI Analysis</Text>
                  </TouchableOpacity>
                ) : null}
                {!loading && (
                  <TouchableOpacity style={styles.clearBtn} onPress={clear}>
                    <X size={20} color="#fff" />
                  </TouchableOpacity>
                )}
              </View>
            </View>

            {/* Structured Features Table */}
            {result && (
              <View style={styles.featuresCard}>
                <View style={styles.cardHeader}>
                  <Text style={styles.cardTitle}>Structured Lab Data</Text>
                  <View style={styles.confBadge}><Text style={styles.confText}>{Math.round(result.confidence * 100)}% Conf</Text></View>
                </View>

                <View style={styles.tableContainer}>
                  {/* Table Header */}
                  <View style={styles.tableHeaderRow}>
                    <View style={[styles.tableHeaderCellContainer, { flex: 2, borderRightWidth: 1 }]}>
                      <Text style={styles.tableHeaderCell}>TEST NAME</Text>
                    </View>
                    <View style={[styles.tableHeaderCellContainer, { flex: 1, borderRightWidth: 1 }]}>
                      <Text style={[styles.tableHeaderCell, { textAlign: 'center' }]}>RESULT</Text>
                    </View>
                    <View style={[styles.tableHeaderCellContainer, { flex: 1, borderRightWidth: 1 }]}>
                      <Text style={[styles.tableHeaderCell, { textAlign: 'center' }]}>UNIT</Text>
                    </View>
                    <View style={[styles.tableHeaderCellContainer, { flex: 1.5 }]}>
                      <Text style={[styles.tableHeaderCell, { textAlign: 'center' }]}>REFERENCE</Text>
                    </View>
                  </View>

                  {/* Table Body */}
                  <ScrollView nestedScrollEnabled style={styles.tableBodyScroll}>
                    {Object.entries(result.structured).map(([key, value], idx) => {
                      const isObject = typeof value === 'object' && value !== null && 'value' in value;
                      const displayValue = isObject ? value.value : value;
                      const displayUnit = isObject ? (value as any).unit : '-';
                      const displayRef = isObject ? (value as any).reference_range : '-';

                      return (
                        <View key={`${key}-${idx}`} style={[
                          styles.tableRow,
                          idx % 2 === 0 ? styles.tableRowEven : styles.tableRowOdd
                        ]}>
                          <View style={[styles.tableCell, { flex: 2, borderRightWidth: 1, borderRightColor: '#f1f5f9' }]}>
                            <Text style={styles.tableCellTextKey}>{key}</Text>
                          </View>
                          <View style={[styles.tableCell, { flex: 1, alignItems: 'center', borderRightWidth: 1, borderRightColor: '#f1f5f9' }]}>
                            <Text style={styles.tableCellTextValue}>{displayValue}</Text>
                          </View>
                          <View style={[styles.tableCell, { flex: 1, alignItems: 'center', borderRightWidth: 1, borderRightColor: '#f1f5f9' }]}>
                            <Text style={styles.tableCellTextUnit}>{displayUnit}</Text>
                          </View>
                          <View style={[styles.tableCell, { flex: 1.5, alignItems: 'center' }]}>
                            <Text style={styles.tableCellTextRef}>{displayRef}</Text>
                          </View>
                        </View>
                      );
                    })}
                  </ScrollView>
                </View>

                {/* Show raw text as fallback or for verification */}
                {(result as any).rawText && (result as any).rawText.length > 0 && (
                  <TouchableOpacity style={styles.rawTextToggle}>
                    <Text style={styles.rawTextToggleText}>View Raw OCR Text</Text>
                  </TouchableOpacity>
                )}
              </View>
            )}
          </View>
        )}

        {/* AI MODEL SELECTION & RESULTS */}
        {result && (
          <View style={styles.aiWorkspace}>
            <TouchableOpacity style={styles.newScanBtn} onPress={clear}>
              <RotateCcw size={16} color="#3b82f6" />
              <Text style={styles.newScanText}>Clear and New Analysis</Text>
            </TouchableOpacity>

            <View style={styles.disclaimerBox}>
              <FontAwesome5 name="info-circle" size={12} color="#64748b" />
              <Text style={styles.disclaimerText}>
                Disclaimer: This Clinical Decision Support System (CDSS) provides AI-driven insights for educational and administrative assistance only. Final clinical diagnosis and treatment decisions must be made by a qualified healthcare professional.
              </Text>
            </View>
          </View>
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#eff6ff" },
  scroll: { padding: 16, paddingBottom: 40 },
  pageHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 },
  pageTitle: { fontSize: 20, fontWeight: '700', color: '#1e293b' },
  pageSubtitle: { fontSize: 13, color: '#64748b' },
  aiBadge: { flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: '#3b82f6', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 20 },
  aiBadgeText: { color: '#fff', fontSize: 11, fontWeight: '700' },

  uploadCard: { backgroundColor: '#fff', borderRadius: 20, borderStyle: 'dashed', borderWidth: 2, borderColor: '#cbd5e1', padding: 32 },
  emptyState: { alignItems: 'center' },
  iconCircle: { width: 80, height: 80, borderRadius: 40, backgroundColor: '#eff6ff', alignItems: 'center', justifyContent: 'center', marginBottom: 20 },
  emptyTitle: { fontSize: 18, fontWeight: '700', color: '#1e293b', marginBottom: 8 },
  emptyDesc: { fontSize: 14, color: '#64748b', textAlign: 'center', lineHeight: 20, marginBottom: 24 },
  btnRow: { flexDirection: 'row', gap: 12 },
  actionBtn: { flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: '#3b82f6', paddingVertical: 12, paddingHorizontal: 24, borderRadius: 12 },
  btnSecondary: { backgroundColor: '#fff', borderWidth: 1, borderColor: '#e2e8f0' },
  btnText: { fontSize: 14, fontWeight: '600', color: '#fff' },
  textDark: { color: '#475569' },

  workspaceContainer: { gap: 16, marginBottom: 16 },
  previewCard: { backgroundColor: '#fff', borderRadius: 20, padding: 12, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 10, elevation: 2 },
  previewContainer: { width: '100%', height: 250, backgroundColor: '#f8fafc', borderRadius: 12, overflow: 'hidden', position: 'relative' },
  previewImage: { width: '100%', height: '100%' },
  loadingOverlay: { ...StyleSheet.absoluteFillObject, backgroundColor: 'rgba(255,255,255,0.8)', alignItems: 'center', justifyContent: 'center', gap: 12 },
  loadingText: { color: '#3b82f6', fontSize: 14, fontWeight: '700' },
  analyzeBtn: { position: 'absolute', bottom: 12, left: 12, right: 12, backgroundColor: '#3b82f6', flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, padding: 12, borderRadius: 10 },
  clearBtn: { position: 'absolute', top: 10, right: 10, backgroundColor: 'rgba(0,0,0,0.4)', width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center' },

  featuresCard: { backgroundColor: '#fff', borderRadius: 24, padding: 16, shadowColor: '#3b82f6', shadowOpacity: 0.1, shadowRadius: 20, elevation: 4, borderWidth: 1, borderColor: '#e2e8f0' },
  cardHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 },
  cardTitle: { fontSize: 18, fontWeight: '800', color: '#1e293b', letterSpacing: -0.5 },
  confBadge: { backgroundColor: '#dcfce7', paddingHorizontal: 10, paddingVertical: 4, borderRadius: 8 },
  confText: { fontSize: 11, fontWeight: '800', color: '#16a34a' },

  tableContainer: { width: '50%', alignSelf: 'center', borderRadius: 12, overflow: 'hidden', borderWidth: 1.5, borderColor: '#e2e8f0' },
  tableHeaderRow: { flexDirection: 'row', backgroundColor: '#f1f5f9', borderBottomWidth: 1.5, borderBottomColor: '#cbd5e1' },
  tableHeaderCellContainer: { paddingVertical: 8, paddingHorizontal: 12, justifyContent: 'center', borderColor: '#cbd5e1' },
  tableHeaderCell: { fontSize: 9, fontWeight: '800', color: '#64748b', letterSpacing: 1 },
  tableBodyScroll: { maxHeight: 400 },
  tableRow: { flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: '#f1f5f9', minHeight: 36 },
  tableRowEven: { backgroundColor: '#fff' },
  tableRowOdd: { backgroundColor: '#f8fafc' },
  tableCell: { paddingVertical: 6, paddingHorizontal: 10, justifyContent: 'center' },
  tableCellTextKey: { fontSize: 11, color: '#1e293b', fontWeight: '700' },
  tableCellTextValue: { fontSize: 12, color: '#3b82f6', fontWeight: '800' },
  tableCellTextUnit: { fontSize: 10, color: '#64748b', fontWeight: '500' },
  tableCellTextRef: { fontSize: 10, color: '#94a3b8', fontWeight: '500', fontStyle: 'italic' },

  rawTextToggle: { marginTop: 16, padding: 8, alignItems: 'center' },
  rawTextToggleText: { fontSize: 12, color: '#94a3b8', textDecorationLine: 'underline' },

  aiWorkspace: { marginTop: 8 },
  sectionHeader: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 },
  sectionTitle: { fontSize: 16, fontWeight: '700', color: '#1e293b' },
  clearAllBtn: { flexDirection: 'row', alignItems: 'center', gap: 4, paddingHorizontal: 10, paddingVertical: 6, backgroundColor: '#f8fafc', borderRadius: 8, borderWidth: 1, borderColor: '#e2e8f0' },
  clearAllText: { fontSize: 11, color: '#64748b', fontWeight: '600' },

  newScanBtn: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, padding: 16, backgroundColor: '#fff', borderRadius: 12, borderWidth: 1, borderColor: '#e2e8f0' },
  newScanText: { color: '#3b82f6', fontWeight: '600', fontSize: 14 },

  // CDSS NOTIFICATIONS
  notificationSection: { marginBottom: 20 },
  alertCount: { backgroundColor: '#ef4444', paddingHorizontal: 6, paddingVertical: 2, borderRadius: 10, marginLeft: 8 },
  alertCountText: { color: '#fff', fontSize: 10, fontWeight: '700' },
  emptyNotifications: { backgroundColor: '#fff', borderRadius: 16, padding: 20, alignItems: 'center', borderWidth: 1, borderColor: '#e2e8f0', borderStyle: 'dashed' },
  emptyNotifText: { fontSize: 12, color: '#94a3b8', textAlign: 'center' },
  notifList: { gap: 12 },
  notifCard: { backgroundColor: '#fff', borderRadius: 16, padding: 16, shadowColor: '#000', shadowOpacity: 0.05, shadowRadius: 10, elevation: 2, borderLeftWidth: 4 },
  notifBorderHigh: { borderLeftColor: '#ef4444' },
  notifBorderMedium: { borderLeftColor: '#f59e0b' },
  notifBorderLow: { borderLeftColor: '#10b981' },
  notifHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 },
  notifRisk: { fontSize: 13, fontWeight: '700' },
  notifTextHigh: { color: '#b91c1c' },
  notifTextMedium: { color: '#b45309' },
  notifTextLow: { color: '#047857' },
  notifBadge: { paddingHorizontal: 6, paddingVertical: 2, borderRadius: 4 },
  notifBadgeHigh: { backgroundColor: '#fee2e2' },
  notifBadgeMedium: { backgroundColor: '#fef3c7' },
  notifBadgeLow: { backgroundColor: '#dcfce7' },
  notifBadgeText: { fontSize: 9, fontWeight: '700' },
  notifBadgeTextHigh: { color: '#ef4444' },
  notifBadgeTextMedium: { color: '#d97706' },
  notifBadgeTextLow: { color: '#16a34a' },
  notifBody: { gap: 6, marginBottom: 12 },
  notifRow: { flexDirection: 'row', gap: 8 },
  notifLabel: { fontSize: 11, color: '#64748b', width: 60 },
  notifValue: { fontSize: 11, color: '#334155', flex: 1 },
  notifFooter: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', borderTopWidth: 1, borderTopColor: '#f1f5f9', paddingTop: 10 },
  notifTime: { fontSize: 10, color: '#94a3b8' },
  notifReviewBtn: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 6, backgroundColor: '#f8fafc', borderWidth: 1, borderColor: '#e2e8f0' },
  notifReviewText: { fontSize: 11, color: '#475569', fontWeight: '600' },

  // DISCLAIMER
  disclaimerBox: { flexDirection: 'row', gap: 10, marginTop: 24, padding: 16, backgroundColor: '#f8fafc', borderRadius: 12, borderLeftWidth: 4, borderLeftColor: '#cbd5e1', alignItems: 'flex-start' },
  disclaimerText: { fontSize: 11, color: '#64748b', flex: 1, fontStyle: 'italic', lineHeight: 16 },
});
