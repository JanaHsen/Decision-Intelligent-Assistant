export default function SourceTickets({ tickets }) {
  if (!tickets || tickets.length === 0) return null;

  return (
    <div className="section">
      <h2>Retrieved Source Tickets</h2>
      <div className="tickets-list">
        {tickets.map((ticket, i) => (
          <div className="ticket-card" key={ticket.tweet_id || i}>
            <div className="ticket-header">
              <span className="ticket-num">Ticket #{i + 1}</span>
              <span className="similarity-badge">
                {(ticket.similarity_score * 100).toFixed(1)}% match
              </span>
            </div>
            <div className="ticket-body">
              <p className="ticket-label">Customer</p>
              <p className="ticket-text">{ticket.text}</p>
              <p className="ticket-label">Brand Response</p>
              <p className="ticket-text">{ticket.response}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}