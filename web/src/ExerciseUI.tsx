import { Icon } from './Icon';

export function TurnIndicator({ color }: { color: string }) {
  return <span className="exercise-turn"><i className={'side-dot ' + (color === 'white' ? 'white' : 'black')} />{color === 'white' ? 'Weiß' : 'Schwarz'} am Zug</span>;
}

export function ExercisePrompt({ title, color, kind }: { title: string; color: string; kind: string }) {
  return <header className="exercise-prompt"><div className="exercise-prompt-meta"><span className="exercise-prompt-icon"><Icon name="book" size={19} /></span><span>{kind}</span><TurnIndicator color={color} /></div><h3>{title}</h3></header>;
}

export function ExerciseHint({ text }: { text: string }) {
  return <div className="exercise-hint" role="status"><Icon name="bulb" size={21} /><div><strong>Dein Hinweis</strong><p>{text}</p></div></div>;
}
