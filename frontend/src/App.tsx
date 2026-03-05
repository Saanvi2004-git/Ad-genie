import React, { useState } from 'react';
import axios from 'axios';
import { 
  Sparkles, 
  Upload, 
  Type, 
  Target, 
  Twitter, 
  FileText, 
  Video, 
  BarChart3, 
  Search,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ArrowRight
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

// --- Semantic Components ---

const Navbar = () => (
  <nav className="border-b border-desert-coral/10 bg-desert-peach/40 backdrop-blur-xl sticky top-0 z-50">
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="flex items-center justify-between h-20">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-br from-desert-coral to-desert-peach p-2 rounded-xl shadow-lg">
            <Sparkles className="w-6 h-6 text-white" />
          </div>
          <div>
            <span className="text-2xl font-black tracking-tighter text-earth-dark block leading-none">
              AD GENIE
            </span>
            <span className="text-[10px] font-bold text-desert-coral tracking-[0.2em] uppercase">
              Creative Intelligence
            </span>
          </div>
        </div>
        <div className="hidden md:flex items-center gap-8">
          <span className="text-xs font-bold text-earth-muted uppercase tracking-widest cursor-default">KMIT Major Project</span>
          <div className="h-8 w-[1px] bg-desert-coral/20"></div>
          <button className="bg-earth-dark text-desert-sand px-5 py-2 rounded-full text-xs font-black uppercase tracking-widest hover:bg-earth-muted transition-colors shadow-lg">
            How it works
          </button>
        </div>
      </div>
    </div>
  </nav>
);

const Card = ({ children, className = "", variant = "primary" }) => {
  const variants = {
    primary: "bg-white/40 border-white/60 shadow-soft",
    secondary: "bg-desert-sand/20 border-desert-gold/30 shadow-inner-soft",
    accent: "bg-desert-coral/10 border-desert-coral/20 shadow-soft"
  };
  
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`border backdrop-blur-md rounded-[2.5rem] p-8 ${variants[variant]} ${className}`}
    >
      {children}
    </motion.div>
  );
};

const InputWrapper = ({ label, children }) => (
  <div className="space-y-3">
    <label className="text-xs font-black text-earth-dark uppercase tracking-[0.15em] ml-2 block">
      {label}
    </label>
    {children}
  </div>
);

// --- Main App ---

export default function App() {
  const [topic, setTopic] = useState('');
  const [visualDesc, setVisualDesc] = useState('');
  const [image, setImage] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setImage(file);
      setPreview(URL.createObjectURL(file));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic) return;

    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('topic', topic);
    if (visualDesc) formData.append('visual_description', visualDesc);
    if (image) formData.append('image', image);

    try {
      const response = await axios.post('http://localhost:8005/generate', formData);
      setResult(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Magical connection failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-desert-peach via-desert-apricot to-desert-gold text-earth-dark font-sans selection:bg-desert-coral/40">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 py-16 sm:px-6 lg:px-8">
        
        {/* Hero Area */}
        <div className="text-center mb-24">
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="inline-block px-4 py-1.5 rounded-full bg-desert-coral/10 border border-desert-coral/20 text-desert-coral text-[10px] font-black uppercase tracking-[0.3em] mb-8"
          >
            Multi-Modal AI Strategy Agent
          </motion.div>
          <h1 className="text-6xl sm:text-8xl font-black text-earth-dark mb-8 tracking-tighter leading-none">
            Where Marketing <br/>
            <span className="text-desert-coral">Meets Magic</span>
          </h1>
          <p className="text-xl text-earth-muted max-w-2xl mx-auto font-medium leading-relaxed">
            Harnessing generative vision and linguistic intelligence to automate your entire content ecosystem.
          </p>
        </div>

        <div className="grid lg:grid-cols-12 gap-12 items-start">
          
          {/* Input Panel */}
          <div className="lg:col-span-5 space-y-8">
            <Card className="!p-10 relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-desert-coral/5 rounded-full -mr-16 -mt-16 blur-3xl"></div>
              
              <form onSubmit={handleSubmit} className="space-y-10">
                <InputWrapper label="Campaign Essence">
                  <textarea
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    placeholder="Describe your product mission..."
                    className="w-full bg-white/50 border border-desert-gold/50 rounded-2xl p-5 text-earth-dark placeholder-earth-muted/40 focus:ring-4 focus:ring-desert-coral/10 focus:border-desert-coral transition-all outline-none min-h-[160px] text-lg font-medium shadow-inner-soft"
                  />
                </InputWrapper>

                <InputWrapper label="Visual Intelligence">
                  <div className="relative group border-2 border-dashed border-desert-gold/60 rounded-3xl p-6 transition-all hover:bg-white/30 bg-desert-sand/10">
                    <input type="file" accept="image/*" onChange={handleImageChange} className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" />
                    
                    {preview ? (
                      <div className="relative aspect-video rounded-2xl overflow-hidden shadow-2xl">
                        <img src={preview} alt="Preview" className="w-full h-full object-cover" />
                        <div className="absolute inset-0 bg-earth-dark/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity backdrop-blur-sm">
                          <p className="text-xs font-black uppercase tracking-widest text-white">Replace Media</p>
                        </div>
                      </div>
                    ) : (
                      <div className="py-10 flex flex-col items-center justify-center text-earth-muted">
                        <div className="bg-desert-gold/20 p-4 rounded-2xl mb-4 group-hover:scale-110 transition-transform">
                          <Upload className="w-8 h-8 text-desert-coral" />
                        </div>
                        <p className="text-sm font-bold uppercase tracking-wider">Drop visual cue</p>
                      </div>
                    )}
                  </div>
                  
                  <input
                    type="text"
                    value={visualDesc}
                    onChange={(e) => setVisualDesc(e.target.value)}
                    placeholder="Or describe the aesthetic manually..."
                    className="mt-4 w-full bg-white/50 border border-desert-gold/50 rounded-2xl p-4 text-sm text-earth-dark outline-none focus:border-desert-coral shadow-inner-soft font-medium"
                  />
                </InputWrapper>

                <button
                  type="submit"
                  disabled={loading || !topic}
                  className="w-full bg-earth-dark disabled:bg-earth-muted text-desert-sand font-black py-6 rounded-[2rem] shadow-2xl shadow-earth-dark/20 transition-all flex items-center justify-center gap-3 group overflow-hidden relative"
                >
                  <motion.div className="absolute inset-0 bg-gradient-to-r from-desert-coral/0 via-white/10 to-desert-coral/0" animate={{ x: ['-100%', '100%'] }} transition={{ repeat: Infinity, duration: 2 }} />
                  {loading ? (
                    <Loader2 className="w-6 h-6 animate-spin" />
                  ) : (
                    <>
                      <span className="uppercase tracking-[0.2em] text-sm">Invoke Genie</span>
                      <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                    </>
                  )}
                </button>
              </form>
            </Card>

            <AnimatePresence>
              {error && (
                <motion.div 
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="bg-white/40 border-l-4 border-desert-coral rounded-2xl p-5 flex gap-4 text-earth-dark items-start shadow-soft"
                >
                  <AlertCircle className="w-6 h-6 text-desert-coral shrink-0" />
                  <p className="text-sm font-bold leading-relaxed">{error}</p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Results Panel */}
          <div className="lg:col-span-7 space-y-10">
            {loading ? (
              <div className="h-[600px] flex flex-col items-center justify-center space-y-8 bg-white/20 rounded-[3rem] border border-white/40">
                <div className="relative">
                  <motion.div 
                    animate={{ rotate: 360 }}
                    transition={{ repeat: Infinity, duration: 8, ease: "linear" }}
                    className="w-32 h-32 border-2 border-dashed border-desert-coral rounded-full"
                  />
                  <Loader2 className="w-8 h-8 text-desert-coral animate-spin absolute inset-0 m-auto" />
                </div>
                <div className="text-center">
                  <p className="text-earth-dark font-black text-xl uppercase tracking-tighter">Synthesizing Strategy</p>
                  <p className="text-earth-muted font-medium">Blending vision with market logic</p>
                </div>
              </div>
            ) : result ? (
              <motion.div 
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="space-y-8"
              >
                {/* Meta Row */}
                <div className="grid sm:grid-cols-2 gap-6">
                  <Card className="relative overflow-hidden group hover:scale-[1.02] transition-transform">
                    <div className="absolute top-0 right-0 p-4 opacity-10"><BarChart3 className="w-12 h-12" /></div>
                    <SectionTitle icon={CheckCircle2} title="Visual Core" />
                    <div className="flex flex-wrap gap-2 mb-4">
                      {result.visual_aesthetic.colors.map((c, i) => (
                        <span key={i} className="text-[10px] bg-earth-dark text-desert-sand px-3 py-1 rounded-full font-black uppercase tracking-widest">
                          {c}
                        </span>
                      ))}
                    </div>
                    <p className="text-sm text-earth-muted font-bold italic leading-relaxed">"{result.visual_aesthetic.mood}"</p>
                  </Card>

                  <Card variant="secondary" className="hover:scale-[1.02] transition-transform">
                    <SectionTitle icon={Target} title="Semantic Bridge" />
                    <p className="text-lg text-earth-dark font-black tracking-tight mb-2">{result.topic_semantics.main_theme}</p>
                    <div className="inline-block px-3 py-1 rounded-lg bg-desert-coral text-white text-[10px] font-black uppercase tracking-widest">
                      {result.topic_semantics.brand_tone} Identity
                    </div>
                  </Card>
                </div>

                {/* Intelligence Card */}
                <Card variant="accent" className="!p-10">
                  <div className="flex justify-between items-start mb-8">
                    <SectionTitle icon={Search} title="Web Intelligence" />
                    <div className="px-4 py-2 bg-white/40 rounded-2xl text-[10px] font-black uppercase tracking-widest text-earth-dark">
                      Sentiment: <span className="text-desert-coral">{result.web_insight.sentiment}</span>
                    </div>
                  </div>
                  <p className="text-lg text-earth-dark/80 mb-10 leading-relaxed font-medium">
                    {result.web_insight.summary}
                  </p>
                  <div className="grid sm:grid-cols-2 gap-8">
                    <div className="space-y-4">
                      <p className="text-[10px] font-black text-earth-muted uppercase tracking-[0.2em]">Market Waves</p>
                      <ul className="space-y-3">
                        {result.web_insight.key_trends.map((t, i) => (
                          <li key={i} className="flex gap-4 items-center group">
                            <div className="w-1.5 h-1.5 bg-desert-coral rounded-full group-hover:scale-150 transition-transform" />
                            <span className="text-xs font-bold text-earth-dark">{t}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="bg-white/20 p-6 rounded-[2rem] border border-white/40">
                       <p className="text-[10px] font-black text-earth-muted uppercase tracking-[0.2em] mb-4">Insight Score</p>
                       <div className="h-4 w-full bg-white/30 rounded-full overflow-hidden border border-white/50">
                          <motion.div initial={{ width: 0 }} animate={{ width: '85%' }} className="h-full bg-gradient-to-r from-desert-coral to-desert-peach" />
                       </div>
                    </div>
                  </div>
                </Card>

                {/* Campaign Artifacts */}
                <div className="space-y-8">
                  <div className="flex items-center gap-4 px-4">
                    <Sparkles className="w-5 h-5 text-desert-coral" />
                    <h3 className="text-sm font-black text-earth-dark uppercase tracking-[0.3em]">Campaign Artifacts</h3>
                    <div className="h-[1px] flex-grow bg-desert-coral/20"></div>
                  </div>

                  <div className="grid md:grid-cols-3 gap-6">
                    {result.strategy.tweets.map((t, i) => (
                      <Card key={i} className="!p-6 !rounded-3xl hover:-translate-y-2 transition-transform">
                        <Twitter className="w-5 h-5 text-desert-coral mb-4" />
                        <p className="text-xs font-bold leading-relaxed text-earth-dark/80">{t}</p>
                      </Card>
                    ))}
                  </div>

                  <div className="grid sm:grid-cols-2 gap-8">
                    <Card className="!p-10 !rounded-[3rem]">
                      <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 bg-desert-gold/20 rounded-2xl"><FileText className="w-6 h-6 text-earth-dark" /></div>
                        <h4 className="font-black text-earth-dark uppercase tracking-tighter text-sm">Editorial Concept</h4>
                      </div>
                      <p className="font-black text-lg text-earth-dark mb-4 leading-tight">{result.strategy.blog_title}</p>
                      <p className="text-xs text-earth-muted leading-relaxed font-bold">{result.strategy.blog_summary}</p>
                    </Card>
                    
                    <Card className="!p-10 !rounded-[3rem] bg-earth-dark text-desert-sand">
                      <div className="flex items-center gap-3 mb-6">
                        <div className="p-3 bg-white/10 rounded-2xl"><Video className="w-6 h-6 text-desert-coral" /></div>
                        <h4 className="font-black text-desert-sand uppercase tracking-tighter text-sm">Motion Script</h4>
                      </div>
                      <p className="font-black text-lg mb-6 leading-tight">{result.strategy.video_script_title}</p>
                      <div className="space-y-3">
                         {result.strategy.video_script_scenes.slice(0, 3).map((s, i) => (
                           <div key={i} className="flex gap-3 items-start border-l-2 border-desert-coral/30 pl-4 py-1">
                             <span className="text-[10px] font-black text-desert-coral">{i+1}</span>
                             <p className="text-[10px] font-bold leading-tight text-desert-sand/70">{s}</p>
                           </div>
                         ))}
                      </div>
                    </Card>
                  </div>
                </div>

              </motion.div>
            ) : (
              <div className="h-[600px] border-4 border-dashed border-desert-coral/10 rounded-[4rem] flex flex-col items-center justify-center text-earth-muted/30">
                <BarChart3 className="w-20 h-20 mb-6" />
                <p className="font-black text-sm uppercase tracking-[0.4em]">Awaiting Generation</p>
              </div>
            )}
          </div>

        </div>
      </main>

      <footer className="py-20">
        <div className="max-w-7xl mx-auto px-4 text-center">
           <div className="flex justify-center gap-2 mb-10">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="w-1.5 h-1.5 rounded-full bg-desert-coral/30" />
              ))}
           </div>
           <p className="text-earth-dark font-black text-xs uppercase tracking-[0.4em] mb-4 opacity-60">
             AD GENIE • KMIT CSE 2026
           </p>
           <p className="text-[10px] text-earth-muted font-bold tracking-widest uppercase">
             Multi-Modal Strategy Synthesis Engine
           </p>
        </div>
      </footer>
    </div>
  );
}
