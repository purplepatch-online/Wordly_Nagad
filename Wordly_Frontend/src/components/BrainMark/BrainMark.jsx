// Wordly's brain mark. One half is drawn and mirrored, so the two sides always match.
// The silhouette takes the text colour of whatever wraps it; the folds use --brain-fold.
const HALF = 'M32 11c-4-4-12-3-13.5 2-5 .5-8 5.5-6 10-4 3-3.5 9.5 1 11.5-1 5 3 9.5 8 9'
  + 'c2 4 7.5 5 10.5 2.5V11z';
// Gyri: a long S inside the lobe, plus two short creases towards the edge.
const FOLDS = 'M25 16c-4.5 3.5-5 9-1 12.5-4 3-4.5 8.5-1 12M17.5 21.5c2.6.6 4.6 2.2 5.6 4.3M18 36.5c2-1.4 4.4-1.8 6.4-1';

export default function BrainMark({ className = '', size = 34 }) {
  return (
    <svg className={className} width={size} height={size} viewBox="8 7 48 44" role="img" aria-hidden="true" focusable="false">
      <g fill="currentColor">
        <path d={HALF} />
        <path d={HALF} transform="translate(64 0) scale(-1 1)" />
      </g>
      <g fill="none" stroke="var(--brain-fold, rgba(0,0,0,.3))" strokeWidth="2.3" strokeLinecap="round">
        <path d={FOLDS} />
        <path d={FOLDS} transform="translate(64 0) scale(-1 1)" />
        <path d="M32 14v30" />
      </g>
    </svg>
  );
}
