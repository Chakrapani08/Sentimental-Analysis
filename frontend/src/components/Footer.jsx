export default function Footer({ fileName }) {
  return (
    <footer className="footer">
      <span>Sentiment Analysis Pipeline · VADER + TextBlob</span>
      {fileName && <span>{fileName}</span>}
    </footer>
  );
}
