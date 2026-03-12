import React from 'react';
import { Link } from 'react-router-dom';
import { useSelector } from 'react-redux';

export default function HomePage() {
  const { isAuthenticated } = useSelector((state) => state.auth);

  return (
    <div className="min-h-screen">
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary-950/50 via-dark-950 to-purple-950/30" />
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary-500/10 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl" />

        <div className="relative max-w-5xl mx-auto px-4 py-24 sm:py-32 text-center">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary-500/10 border border-primary-500/20 text-primary-400 text-sm font-medium mb-8 animate-fade-in">
            <span className="w-2 h-2 rounded-full bg-primary-400 animate-pulse-slow" />
            AI-Powered News Recommendations
          </div>

          <h1 className="text-5xl sm:text-7xl font-display font-extrabold leading-tight mb-6 animate-fade-in">
            <span className="text-dark-100">News That</span>{' '}
            <span className="gradient-text">Fits You,</span>
            <br />
            <span className="text-dark-100">Without the</span>{' '}
            <span className="gradient-text">Bubble.</span>
          </h1>

          <p className="text-xl text-dark-400 max-w-2xl mx-auto mb-10 animate-fade-in leading-relaxed">
            NewsTailor uses hybrid AI recommendations with built-in bias mitigation
            to deliver personalized news while ensuring you see diverse perspectives.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 animate-fade-in">
            {isAuthenticated ? (
              <Link to="/feed" className="btn-primary text-lg px-8 py-3">
                Go to My Feed →
              </Link>
            ) : (
              <>
                <Link to="/register" className="btn-primary text-lg px-8 py-3">
                  Get Started Free →
                </Link>
                <Link to="/login" className="btn-secondary text-lg px-8 py-3">
                  Sign In
                </Link>
              </>
            )}
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-4 py-20">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-display font-bold text-dark-100 mb-4">
            How It Works
          </h2>
          <p className="text-dark-400 max-w-xl mx-auto">
            Three powerful systems work together to give you the best news experience.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <div className="glass-card p-8 text-center group hover:border-primary-500/30 transition-all duration-300">
            <div className="w-16 h-16 mx-auto mb-6 rounded-2xl bg-primary-500/10 border border-primary-500/20 flex items-center justify-center text-3xl group-hover:scale-110 transition-transform">
              🤖
            </div>
            <h3 className="text-lg font-semibold text-dark-100 mb-3">Hybrid AI Engine</h3>
            <p className="text-sm text-dark-400 leading-relaxed">
              Combines collaborative filtering (what similar users like) with content-based
              filtering (what matches your reading history) using a 70/30 blend that adapts to your feedback.
            </p>
          </div>

          <div className="glass-card p-8 text-center group hover:border-purple-500/30 transition-all duration-300">
            <div className="w-16 h-16 mx-auto mb-6 rounded-2xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-3xl group-hover:scale-110 transition-transform">
              🛡️
            </div>
            <h3 className="text-lg font-semibold text-dark-100 mb-3">Bias Mitigation</h3>
            <p className="text-sm text-dark-400 leading-relaxed">
              Our diversity injector measures Shannon entropy across topic distributions.
              When filter bubbles are detected, it injects articles from underrepresented
              topics to broaden your perspective.
            </p>
          </div>

          <div className="glass-card p-8 text-center group hover:border-pink-500/30 transition-all duration-300">
            <div className="w-16 h-16 mx-auto mb-6 rounded-2xl bg-pink-500/10 border border-pink-500/20 flex items-center justify-center text-3xl group-hover:scale-110 transition-transform">
              📊
            </div>
            <h3 className="text-lg font-semibold text-dark-100 mb-3">Transparent Metrics</h3>
            <p className="text-sm text-dark-400 leading-relaxed">
              See your NDCG@10 accuracy scores, diversity entropy measurements, and topic
              distributions in real-time. Full transparency over how your feed is curated.
            </p>
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-4 py-20">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-display font-bold text-dark-100 mb-4">
            The Technology Stack
          </h2>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { name: 'SBERT Embeddings', desc: 'all-MiniLM-L6-v2 for semantic article understanding', color: 'primary' },
            { name: 'FAISS Index', desc: 'Fast approximate nearest neighbor search at scale', color: 'purple' },
            { name: 'SVD Filtering', desc: 'Surprise library for collaborative user-item filtering', color: 'pink' },
            { name: 'LDA Topics', desc: 'Gensim topic modeling for 10-topic article clustering', color: 'cyan' },
          ].map((tech) => (
            <div key={tech.name} className="glass-card p-5 hover:border-primary-500/20 transition-all duration-200">
              <h4 className="font-semibold text-dark-200 mb-1">{tech.name}</h4>
              <p className="text-xs text-dark-400 leading-relaxed">{tech.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <footer className="border-t border-dark-800/50 py-8">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <p className="text-dark-500 text-sm">
            © 2024 NewsTailor. Built with ❤️ using React, FastAPI, and advanced ML.
          </p>
        </div>
      </footer>
    </div>
  );
}
