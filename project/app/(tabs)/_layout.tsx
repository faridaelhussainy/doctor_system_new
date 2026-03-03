import { Tabs } from "expo-router";
import { LayoutDashboard, FileText, Calendar, Bell, Bot, UserCircle } from "lucide-react-native";
import React from "react";
import { View, StyleSheet } from "react-native";
import TopNavHeader from "@/components/TopNavHeader";

export default function TabLayout() {
  return (
    <View style={styles.wrapper}>
      <TopNavHeader />
      <Tabs
        screenOptions={{
          tabBarActiveTintColor: "#1e40af",
          tabBarInactiveTintColor: "#64748b",
          headerShown: false,
          tabBarStyle: { display: "none" },
          tabBarLabelStyle: { fontSize: 11, fontWeight: "600" as const },
        }}
      >
        <Tabs.Screen
          name="index"
          options={{
            title: "Dashboard",
            tabBarIcon: ({ color }: { color: string }) => <LayoutDashboard size={24} color={color} />,
          }}
        />
        <Tabs.Screen
          name="patients"
          options={{
            title: "Patients",
            tabBarIcon: ({ color }: { color: string }) => <FileText size={24} color={color} />,
          }}
        />
        <Tabs.Screen
          name="appointments"
          options={{
            title: "Appointments",
            tabBarIcon: ({ color }: { color: string }) => <Calendar size={24} color={color} />,
          }}
        />
        <Tabs.Screen
          name="ai-assistant"
          options={{
            title: "AI Assistant",
            tabBarIcon: ({ color }: { color: string }) => <Bot size={24} color={color} />,
          }}
        />
        <Tabs.Screen
          name="alerts"
          options={{
            title: "Alerts",
            tabBarIcon: ({ color }: { color: string }) => <Bell size={24} color={color} />,
          }}
        />
        <Tabs.Screen
          name="profile"
          options={{
            title: "Profile",
            tabBarIcon: ({ color }: { color: string }) => <UserCircle size={24} color={color} />,
          }}
        />
      </Tabs>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { flex: 1 },
});
