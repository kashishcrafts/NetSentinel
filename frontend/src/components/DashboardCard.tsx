type DashboardCardProps = {
  label: string;
  value: number;
};

function DashboardCard({ label, value }: DashboardCardProps) {
  return (
    <div className="rounded-3xl border border-cyber-700 bg-cyber-800 p-6 shadow-glow">
      <p className="font-display text-7xl leading-none">{value.toLocaleString()}</p>
      <p className="mt-4 text-slate-300">{label}</p>
    </div>
  );
}

export default DashboardCard;
