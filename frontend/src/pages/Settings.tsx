import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useRole } from '@/contexts/RoleContext';
import { Switch } from '@/components/ui/switch';
import { Label } from '@/components/ui/label';

const detectionOptions = [
  ['inactivity', 'Inactivity alerts'],
  ['pattern', 'Pattern change alerts'],
  ['erratic', 'Erratic behavior alerts'],
  ['routine', 'Missing routine alerts'],
] as const;

export default function SettingsPage() {
  const { role, userName } = useRole();
  const accountType = role === 'family' ? 'Family Member' : role === 'supervisor' ? 'Supervisor' : 'Primary Caregiver';

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Settings</h1>

      <Card>
        <CardHeader>
          <CardTitle>Account Information</CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="space-y-3">
            <div><dt className="text-sm text-muted-foreground">Name</dt><dd>{userName}</dd></div>
            <div><dt className="text-sm text-muted-foreground">Account type</dt><dd>{accountType}</dd></div>
          </dl>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Notifications</CardTitle>
          <CardDescription>Coming soon. Email and push alerts are unavailable.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <Label htmlFor="settings-notifications">Enable notifications</Label>
            <Switch id="settings-notifications" checked={false} disabled />
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Alert Detection</CardTitle>
          <CardDescription>Coming soon. The server currently controls alert types and thresholds.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {detectionOptions.map(([id, label]) => (
            <div key={id} className="flex items-center justify-between">
              <Label htmlFor={`settings-alert-${id}`}>{label}</Label>
              <Switch id={`settings-alert-${id}`} disabled />
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Privacy &amp; Security</CardTitle>
          <CardDescription>Data sharing controls and audit logs are coming soon.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-muted-foreground">
          <p>Activity and alerts are stored in server memory and cleared when the server restarts.</p>
          <p>If a server administrator enables Gemini, activity levels and anomaly descriptions are sent to Google for explanations.</p>
        </CardContent>
      </Card>
    </div>
  );
}
