import Brand from "../components/Brand";
import Theme from "../components/Theme";
const roles = [
  ["Student", "Find academic rules and class deadlines."],
  ["Faculty", "Consult department sources and circulars."],
  ["Class coordinator", "Post notices and organize class events."],
  ["Administrator", "Manage accounts and index campus documents."],
];
export default function Home() {
  return (
    <>
      <header className="bar">
        <Brand />
        <nav>
          <a href="#how">How it works</a>
          <a href="#features">Features</a>
          <a href="#roles">Roles</a>
        </nav>
        <div className="actions">
          <Theme />
          <a className="button" href="/login">
            Log in ↗
          </a>
        </div>
      </header>
      <main className="landing">
        <section id="hero" className="hero">
          <div>
            <span className="kicker">CAMPUS KNOWLEDGE ASSISTANT</span>
            <h1>
              Ask your college.
              <br />
              <em>Get answers you can verify.</em>
            </h1>
            <p>
              Ask a question about your college. Find the answer in your
              academic documents and see exactly which page supports it.
            </p>
            <div className="actions">
              <a className="button primary" href="/login">
                Open your workspace ↗
              </a>
              <a className="button" href="#how">
                How it works ↓
              </a>
            </div>
          </div>
          <article className="preview">
            <div className="previewhead">
              <span className="dot" /> Sample conversation
            </div>
            <p className="bubble">
              Where can I check the attendance requirement?
            </p>
            <h3>
              Start with the attendance section in your academic regulations.
            </h3>
            <div className="citation">
              ▤ &nbsp; Academic regulations · Sample source
            </div>
          </article>
        </section>
        <section className="strip">
          Academic regulations <i>✦</i> Course handbooks <i>✦</i> Exam circulars{" "}
          <i>✦</i> Class notices
        </section>
        <section id="bento">
          <div className="kicker">THE WORKSPACE</div>
          <h2>From question to source.</h2>
          <div className="tiles">
            {[
              [
                "01",
                "Document chat",
                "Ask about a rule and inspect the pages behind the answer.",
              ],
              [
                "02",
                "Academic calendar",
                "See upcoming exams, assignments and deadlines.",
              ],
              [
                "03",
                "Class notices",
                "Read updates shared with your class and department.",
              ],
              [
                "04",
                "Saved conversations",
                "Search earlier questions and return to a discussion.",
              ],
            ].map(([n, t, d]) => (
              <article key={n}>
                <small>{n}</small>
                <h3>{t}</h3>
                <p>{d}</p>
              </article>
            ))}
          </div>
        </section>
        <section id="how">
          <div className="kicker">HOW IT WORKS</div>
          <h2>Follow the evidence.</h2>
          <ol className="steps">
            {[
              "Ask a campus question",
              "Retrieve permitted passages",
              "Check the supporting evidence",
              "Read a cited answer or an explanation of missing evidence",
            ].map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ol>
        </section>
        <section id="features">
          <div className="kicker">SOURCE VERIFICATION</div>
          <h2>Built for trust.</h2>
          <div className="tiles">
            <article>
              <h3>Read the supporting page</h3>
              <p>
                Expand a citation to inspect its passage and open the indexed
                PDF.
              </p>
            </article>
            <article>
              <h3>Access follows your account</h3>
              <p>
                Your college, department and class determine which sources and
                updates appear.
              </p>
            </article>
          </div>
        </section>
        <section id="roles">
          <div className="kicker">CAMPUS ACCESS</div>
          <h2>Built for every role.</h2>
          <div className="tiles">
            {roles.map(([t, d]) => (
              <article key={t}>
                <h3>{t}</h3>
                <p>{d}</p>
              </article>
            ))}
          </div>
        </section>
        <section>
          <h2>Sample feedback</h2>
          <div className="tiles">
            {[
              "I want to check the page behind an attendance answer.",
              "I need one place to look up class deadlines.",
              "I want to see which questions need better sources.",
            ].map((t) => (
              <article key={t}>
                <small>Sample</small>
                <p>{t}</p>
              </article>
            ))}
          </div>
        </section>
        <section>
          <h2>Common questions</h2>
          {[
            [
              "How do I verify a source?",
              "Expand a citation to inspect its supporting passage. For retained PDFs, open the original at the cited page.",
            ],
            [
              "Can I ask by voice?",
              "Choose English or Telugu in chat and enable the microphone in a supported browser.",
            ],
            [
              "Who can register?",
              "Students can create an account. Campus administrators provision staff accounts.",
            ],
            [
              "Which documents can I access?",
              "Your college and department determine the sources available to your account.",
            ],
            [
              "What if a source is missing?",
              "The assistant abstains when the evidence is insufficient. You can report the missing source.",
            ],
            [
              "How do I sign in?",
              "Use your campus email or registration number and password.",
            ],
          ].map(([q, a]) => (
            <details key={q}>
              <summary>{q}</summary>
              <p>{a}</p>
            </details>
          ))}
        </section>
        <section className="cta">
          <h2>Ask your first campus question.</h2>
          <a className="button primary" href="/login">
            Get started ↗
          </a>
        </section>
      </main>
      <footer>
        <Brand />
        <a href="/register">Student registration</a>
      </footer>
    </>
  );
}
