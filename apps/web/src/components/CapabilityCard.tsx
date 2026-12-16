interface CapabilityCardProps {
  number: string;
  title: string;
  description: string;
}

export function CapabilityCard({ number, title, description }: CapabilityCardProps) {
  return (
    <article className="capability">
      <span className="card-number">{number}</span>
      <h3>{title}</h3>
      <p>{description}</p>
    </article>
  );
}
