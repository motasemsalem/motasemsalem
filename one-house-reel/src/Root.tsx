import { Composition, Folder, Still } from "remotion";
import { SAMPLES, StudioPost } from "./posts/Studio";
import { EditorialPost, EPOST_H, EPOST_W, EPOSTS, ESAMPLES } from "./posts/Editorial";
import { TPOST_H, TPOST_W, TrendyPost, TSAMPLES, TPOSTS } from "./posts/Trendy";
import { CarouselSlide, CPOSTS, CSLIDE_H, CSLIDE_W, slideCount } from "./posts/Carousel";
import { Avatar, Cover, COVER_H, COVER_W, Highlight, HIGHLIGHTS } from "./brand/Identity";
import { PAGE_H, PAGE_W, PROFILE_PAGES, ProfilePage } from "./brand/Profile";
import { FinishingReel } from "./finishing/FinishingReel";
import finishing from "./finishing/timeline.json";
import { OneHouseReel } from "./OneHouseReel";
import { SlabReel } from "./slab/SlabReel";
import { REELS } from "./reels";
import { ReelById } from "./reels/ReelById";
import slab from "./slab/timeline.json";
import { ADS, type AdId, FacebookAd } from "./posts/Ads";
import { FinishingPost, FPOST_H, FPOST_W, FPOSTS, type FPostId, UnitPost, UPOSTS, type UPostId, StructurePost, SPOSTS, type SPostId } from "./posts/Finishing";
import { FacebookPost, POST_H, POST_W, POSTS, type PostId } from "./posts/Posts";
import { BrandMotion, MOTION_FRAMES } from "./motion/BrandMotion";
import { HOUSE_FILM_FPS, HOUSE_FILM_FRAMES, HouseFilm } from "./motion/HouseFilm";
import { SPOT_GUESS_FRAMES, SPOT_ORDER_FRAMES, SPOT_VERDICT_FRAMES, SpotGuess, SpotOrder, SpotVerdict } from "./motion/SpotGames";
import { SPOT_KITCHEN_FRAMES, SPOT_POWER_FRAMES, SPOT_SITE_FRAMES, SpotKitchen, SpotPower, SpotSite } from "./motion/SpotMistake";
import { FIVE_MISTAKES_FRAMES, FiveMistakes } from "./motion/FiveMistakes";
import { FOUR_LIGHTS_FRAMES, FourLights } from "./motion/FourLights";
import { ITEMIZED_FRAMES, ItemizedQuote } from "./motion/ItemizedQuote";
import { EXTRA_FLOOR_FRAMES, ExtraFloor } from "./motion/ExtraFloor";
import { DESIGN_FRAMES, DesignUnit } from "./motion/DesignUnit";
import { GUIDE_FRAMES, StudioGuide } from "./motion/StudioGuide";
import { StudioReel, studioFrames } from "./motion/StudioReel";
import { SAME_FRAMES, SameHouse } from "./motion/SameHouse";
import { SPHINX_FRAMES, SphinxStory } from "./motion/SphinxStory";
import { filmFrames, Steps } from "./motion/Steps";
import { SMALL_ROOM_FRAMES, SmallRoom } from "./motion/SmallRoom";
import { BEHIND_WALL_FRAMES, BehindWall } from "./motion/BehindWall";
import "./theme";
import timeline from "./timeline.json";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="HouseFilm" component={HouseFilm} durationInFrames={HOUSE_FILM_FRAMES} fps={HOUSE_FILM_FPS} width={1080} height={1920} defaultProps={{ score: "oud" as const }} />
      <Composition id="FiveMistakes" component={FiveMistakes} durationInFrames={FIVE_MISTAKES_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotKitchen" component={SpotKitchen} durationInFrames={SPOT_KITCHEN_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotPower" component={SpotPower} durationInFrames={SPOT_POWER_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotSite" component={SpotSite} durationInFrames={SPOT_SITE_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotVerdict" component={SpotVerdict} durationInFrames={SPOT_VERDICT_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotGuess" component={SpotGuess} durationInFrames={SPOT_GUESS_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="SpotOrder" component={SpotOrder} durationInFrames={SPOT_ORDER_FRAMES} fps={24} width={1080} height={1920} />
      <Composition id="FourLights" component={FourLights} durationInFrames={FOUR_LIGHTS_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="SmallRoom" component={SmallRoom} durationInFrames={SMALL_ROOM_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="DesignUnit" component={DesignUnit} durationInFrames={DESIGN_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ fx: false, voice: false }} />
      {(["kitchen", "wardrobe", "home"] as const).map((n) => <Composition key={n} id={`Studio-${n}`} component={StudioReel} durationInFrames={studioFrames(n)} fps={24} width={1080} height={1920} defaultProps={{ film: n, sound: false }} />)}
      <Composition id="StudioGuide" component={StudioGuide} durationInFrames={GUIDE_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ sound: false }} />
      <Composition id="SameHouse" component={SameHouse} durationInFrames={SAME_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ fx: false, track: false }} />
      <Composition id="SphinxStory" component={SphinxStory} durationInFrames={SPHINX_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="OneRoom" component={Steps} durationInFrames={filmFrames("one-room")} fps={24} width={1080} height={1920} defaultProps={{ film: "one-room" as const, score: true }} />
      <Composition id="Stairs" component={Steps} durationInFrames={filmFrames("stairs")} fps={24} width={1080} height={1920} defaultProps={{ film: "stairs" as const, score: true }} />
      <Composition id="Tank" component={Steps} durationInFrames={filmFrames("tank")} fps={24} width={1080} height={1920} defaultProps={{ film: "tank" as const, score: true }} />
      <Composition id="Facade" component={Steps} durationInFrames={filmFrames("facade")} fps={24} width={1080} height={1920} defaultProps={{ film: "facade" as const, score: true }} />
      <Composition id="Tower" component={Steps} durationInFrames={filmFrames("tower")} fps={24} width={1080} height={1920} defaultProps={{ film: "tower" as const, score: true }} />
      <Composition id="Path" component={Steps} durationInFrames={filmFrames("path")} fps={24} width={1080} height={1920} defaultProps={{ film: "path" as const, score: true }} />
      <Composition id="Column" component={Steps} durationInFrames={filmFrames("column")} fps={24} width={1080} height={1920} defaultProps={{ film: "column" as const, score: true }} />
      <Composition id="Lobby" component={Steps} durationInFrames={filmFrames("lobby")} fps={24} width={1080} height={1920} defaultProps={{ film: "lobby" as const, score: true }} />
      <Composition id="Ac" component={Steps} durationInFrames={filmFrames("ac")} fps={24} width={1080} height={1920} defaultProps={{ film: "ac" as const, score: true }} />
      <Composition id="Kids" component={Steps} durationInFrames={filmFrames("kids")} fps={24} width={1080} height={1920} defaultProps={{ film: "kids" as const, score: true }} />
      <Composition id="Shop" component={Steps} durationInFrames={filmFrames("shop")} fps={24} width={1080} height={1920} defaultProps={{ film: "shop" as const, score: true }} />
      <Composition id="Garden" component={Steps} durationInFrames={filmFrames("garden")} fps={24} width={1080} height={1920} defaultProps={{ film: "garden" as const, score: true }} />
      <Composition id="PowerTrip" component={Steps} durationInFrames={filmFrames("power_trip")} fps={24} width={1080} height={1920} defaultProps={{ film: "power_trip" as const, score: true }} />
      <Composition id="Window" component={Steps} durationInFrames={filmFrames("window")} fps={24} width={1080} height={1920} defaultProps={{ film: "window" as const, score: true }} />
      <Composition id="Parquet" component={Steps} durationInFrames={filmFrames("parquet")} fps={24} width={1080} height={1920} defaultProps={{ film: "parquet" as const, score: true }} />
      <Composition id="Gypsum" component={Steps} durationInFrames={filmFrames("gypsum")} fps={24} width={1080} height={1920} defaultProps={{ film: "gypsum" as const, score: true }} />
      <Composition id="Pool" component={Steps} durationInFrames={filmFrames("pool")} fps={24} width={1080} height={1920} defaultProps={{ film: "pool" as const, score: true }} />
      <Composition id="Fence" component={Steps} durationInFrames={filmFrames("fence")} fps={24} width={1080} height={1920} defaultProps={{ film: "fence" as const, score: true }} />
      <Composition id="BathBuild" component={Steps} durationInFrames={filmFrames("bath_build")} fps={24} width={1080} height={1920} defaultProps={{ film: "bath_build" as const, score: true }} />
      <Composition id="KitchenBuild" component={Steps} durationInFrames={filmFrames("kitchen_build")} fps={24} width={1080} height={1920} defaultProps={{ film: "kitchen_build" as const, score: true }} />
      <Composition id="Rooftop" component={Steps} durationInFrames={filmFrames("rooftop")} fps={24} width={1080} height={1920} defaultProps={{ film: "rooftop" as const, score: true }} />
      <Composition id="Flat" component={Steps} durationInFrames={filmFrames("flat")} fps={24} width={1080} height={1920} defaultProps={{ film: "flat" as const, score: true }} />
      <Composition id="Villa" component={Steps} durationInFrames={filmFrames("villa")} fps={24} width={1080} height={1920} defaultProps={{ film: "villa" as const, score: true }} />
      <Composition id="BathLayers" component={Steps} durationInFrames={filmFrames("bath-layers")} fps={24} width={1080} height={1920} defaultProps={{ film: "bath-layers" as const, score: true }} />
      <Composition id="WoodDoor" component={Steps} durationInFrames={filmFrames("wood-door")} fps={24} width={1080} height={1920} defaultProps={{ film: "wood-door" as const, score: true }} />
      <Composition id="WaterTrip" component={Steps} durationInFrames={filmFrames("water-trip")} fps={24} width={1080} height={1920} defaultProps={{ film: "water-trip" as const, score: true }} />
      <Composition id="UnitInside" component={Steps} durationInFrames={filmFrames("unit-inside")} fps={24} width={1080} height={1920} defaultProps={{ film: "unit-inside" as const, score: true }} />
      <Composition id="Bordium" component={Steps} durationInFrames={filmFrames("bordium")} fps={24} width={1080} height={1920} defaultProps={{ film: "bordium" as const, score: true }} />
      <Composition id="ExtraFloor" component={ExtraFloor} durationInFrames={EXTRA_FLOOR_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="ItemizedQuote" component={ItemizedQuote} durationInFrames={ITEMIZED_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="BehindWall" component={BehindWall} durationInFrames={BEHIND_WALL_FRAMES} fps={24} width={1080} height={1920} defaultProps={{ score: true }} />
      <Composition id="BrandMotion" component={BrandMotion} durationInFrames={MOTION_FRAMES} fps={30} width={1080} height={1920} />
      <Composition
        id="OneHouseReel"
        component={OneHouseReel}
        // The length comes from the voiceover; see scripts/generate-audio.py.
        durationInFrames={timeline.total}
        fps={timeline.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="FinishingReel"
        component={FinishingReel}
        // The length comes from the voiceover; see scripts/finishing-timeline.py.
        durationInFrames={finishing.total}
        fps={finishing.fps}
        width={1080}
        height={1920}
      />
      <Composition
        id="SlabReel"
        component={SlabReel}
        // The length comes from the voiceover; see REEL=slab scripts/finishing-timeline.py.
        durationInFrames={slab.total}
        fps={slab.fps}
        width={1080}
        height={1920}
      />
      <Folder name="Reels">
        {REELS.map((r) => (
          <Composition key={r.id} id={`reel-${r.id}`} component={ReelById} defaultProps={{ id: r.id }} durationInFrames={r.timeline.total} fps={r.timeline.fps} width={1080} height={1920} />
        ))}
      </Folder>
      <Folder name="FacebookPosts">
        {(Object.keys(POSTS) as PostId[]).map((id, i) => (
          // As long as the reel, so the frozen reel frames inside resolve (a 1-frame Still clamps them to 0). Render frame 0.
          <Composition
            key={id}
            id={`post-${String(i + 1).padStart(2, "0")}-${id}`}
            component={FacebookPost}
            defaultProps={{ id }}
            durationInFrames={timeline.total}
            fps={timeline.fps}
            width={POST_W}
            height={POST_H}
          />
        ))}
      </Folder>
      <Folder name="FinishingPosts">
        {(Object.keys(FPOSTS) as FPostId[]).map((id, i) => (
          <Still key={id} id={`finishing-${String(i + 1).padStart(2, "0")}-${id}`} component={FinishingPost} defaultProps={{ id }} width={FPOST_W} height={FPOST_H} />
        ))}
      </Folder>
      <Folder name="StudioPosts">
        {Object.entries(SAMPLES).map(([id, post]) => (
          <Still key={id} id={`studio-${id}`} component={StudioPost} defaultProps={{ post }} width={FPOST_W} height={FPOST_H} />
        ))}
      </Folder>
      <Folder name="PageIdentity">
        <Still id="page-cover" component={Cover} width={COVER_W} height={COVER_H} />
        <Still id="page-avatar" component={Avatar} width={1080} height={1080} />
        {Object.keys(HIGHLIGHTS).map((id) => (
          <Still key={id} id={`highlight-${id}`} component={Highlight} defaultProps={{ id }} width={1080} height={1920} />
        ))}
      </Folder>
      <Folder name="CompanyProfile">
        {PROFILE_PAGES.map((_, i) => (
          <Still key={i} id={`profile-${i + 1}`} component={ProfilePage} defaultProps={{ n: i + 1 }} width={PAGE_W} height={PAGE_H} />
        ))}
      </Folder>
      <Folder name="EditorialPosts">
        {Object.entries(ESAMPLES).map(([id, post]) => (
          <Still key={id} id={`editorial-${id}`} component={EditorialPost} defaultProps={{ post }} width={EPOST_W} height={EPOST_H} />
        ))}
      </Folder>
      <Folder name="TrendyPosts">
        {Object.entries(TSAMPLES).map(([id, post]) => (
          <Still key={id} id={`trendy-${id}`} component={TrendyPost} defaultProps={{ post }} width={TPOST_W} height={TPOST_H} />
        ))}
      </Folder>
      <Folder name="TrendyFeed">
        {Object.entries(TPOSTS).map(([id, post]) => (
          <Still key={id} id={`tr-${id}`} component={TrendyPost} defaultProps={{ post }} width={TPOST_W} height={TPOST_H} />
        ))}
      </Folder>
      <Folder name="Carousels">
        {Object.entries(CPOSTS).flatMap(([id, post]) =>
          Array.from({ length: slideCount(post) }, (_, n) => (
            <Still key={`${id}-${n}`} id={`car-${id}-${n}`} component={CarouselSlide} defaultProps={{ post, slide: n }} width={CSLIDE_W} height={CSLIDE_H} />
          )),
        )}
      </Folder>
      <Folder name="EditorialFeed">
        {Object.entries(EPOSTS).map(([id, post]) => (
          <Still key={id} id={id} component={EditorialPost} defaultProps={{ post }} width={EPOST_W} height={EPOST_H} />
        ))}
      </Folder>
      <Folder name="StructurePosts">
        {(Object.keys(SPOSTS) as SPostId[]).map((id, i) => (
          <Still key={id} id={`structure-${String(i + 1).padStart(2, "0")}-${id}`} component={StructurePost} defaultProps={{ id }} width={FPOST_W} height={FPOST_H} />
        ))}
      </Folder>
      <Folder name="UnitPosts">
        {(Object.keys(UPOSTS) as UPostId[]).map((id, i) => (
          <Still key={id} id={`unit-${String(i + 1).padStart(2, "0")}-${id}`} component={UnitPost} defaultProps={{ id }} width={FPOST_W} height={FPOST_H} />
        ))}
      </Folder>
      <Folder name="FacebookAds">
        {(Object.keys(ADS) as AdId[]).map((id, i) => (
          <Composition
            key={id}
            id={`ad-${String(i + 1).padStart(2, "0")}-${id}`}
            component={FacebookAd}
            defaultProps={{ id }}
            durationInFrames={timeline.total}
            fps={timeline.fps}
            width={POST_W}
            height={POST_H}
          />
        ))}
      </Folder>
    </>
  );
};
