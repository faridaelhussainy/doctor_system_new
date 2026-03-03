import { Stack } from 'expo-router';

export default function AlertsLayout() {
  return (
    <Stack screenOptions={{ headerShown: true }}>
      <Stack.Screen
        name="index"
        options={{
          title: 'Alerts',
          headerLargeTitle: true,
        }}
      />
    </Stack>
  );
}
