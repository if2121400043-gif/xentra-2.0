import type {Scene} from '../../types/production';
import {FormulaFlowCard} from './FormulaFlowCard';
import {IconColumnsCard} from './IconColumnsCard';
import {MindMapCard} from './MindMapCard';
import {NumberGridCard} from './NumberGridCard';
import {QuizCtaCard} from './QuizCtaCard';
import {ReceiptStampCard} from './ReceiptStampCard';
import {SocialPostCard} from './SocialPostCard';
import {StatCalloutCard} from './StatCalloutCard';
import {TimelineFlowCard} from './TimelineFlowCard';
import {TwoColumnCompareCard} from './TwoColumnCompareCard';

interface InfographicCardRendererProps {
  scene: Scene;
  compact?: boolean;
}

export const InfographicCardRenderer = ({
  scene,
  compact = false,
}: InfographicCardRendererProps) => {
  switch (scene.infographic.card_kind) {
    case 'receipt_stamp':
      return <ReceiptStampCard scene={scene} compact={compact} />;
    case 'number_grid':
      return <NumberGridCard scene={scene} compact={compact} />;
    case 'two_column_compare':
      return <TwoColumnCompareCard scene={scene} compact={compact} />;
    case 'formula_flow':
      return <FormulaFlowCard scene={scene} compact={compact} />;
    case 'icon_columns':
      return <IconColumnsCard scene={scene} compact={compact} />;
    case 'social_post':
      return <SocialPostCard scene={scene} compact={compact} />;
    case 'mind_map':
      return <MindMapCard scene={scene} compact={compact} />;
    case 'timeline_flow':
      return <TimelineFlowCard scene={scene} compact={compact} />;
    case 'quiz_cta':
      return <QuizCtaCard scene={scene} compact={compact} />;
    case 'stat_callout':
    default:
      return <StatCalloutCard scene={scene} compact={compact} />;
  }
};
