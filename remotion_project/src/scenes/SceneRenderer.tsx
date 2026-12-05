import {CalloutQuote} from './CalloutQuote';
import {DataCounter} from './DataCounter';
import {DiscussionCta} from './DiscussionCta';
import {HeroSpotlight} from './HeroSpotlight';
import {HookKinetic} from './HookKinetic';
import {ProcessFlow} from './ProcessFlow';
import {SplitCompare} from './SplitCompare';
import type {SceneProps} from './types';

export const SceneRenderer = (props: SceneProps) => {
  switch (props.scene.scene_template) {
    case 'hook_kinetic':
      return <HookKinetic {...props} />;
    case 'hero_spotlight':
      return <HeroSpotlight {...props} />;
    case 'data_counter':
      return <DataCounter {...props} />;
    case 'split_compare':
      return <SplitCompare {...props} />;
    case 'process_flow':
      return <ProcessFlow {...props} />;
    case 'callout_quote':
      return <CalloutQuote {...props} />;
    case 'discussion_cta':
      return <DiscussionCta {...props} />;
    default:
      return null;
  }
};
