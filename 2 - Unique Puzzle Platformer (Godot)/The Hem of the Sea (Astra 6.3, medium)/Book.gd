extends RefCounted

const ACTS=["The Apron","Rain Department","The Dressing Glass","The Fly Loft","Last Curtain"]
const TITLES=[
"First allowance","Long thread","Selvedge","Bias cut","Button stairs","The hem turns",
"Tin drizzle","Crooked shower","Bucket brigade","Rain in reverse","Cloud pockets","Storm ledger",
"Left is borrowed","Silver lining","Two right shoes","Smoke test","Backwards bow","Double take",
"On the rail","Swing shift","Catch a cloud","Crane dance","Loose weights","After the bell",
"Final fitting","House lights","Strike the sky","Unpick the tide","Bare boards","One last bow"]
const NOTES=[
"The ocean is four metres short.   — Ada, wardrobe",
"Use the long stitches. Nobody in row G can tell.",
"One loose edge. Mind the gap after the green board.",
"Turn the needle. The sea has to fit through a door.",
"The stairs are spare buttons from the admiral’s coat.",
"I left the rain running.   — Pip",
"Rain recipe   /   dried peas and a biscuit tin.",
"Lean through the eye to bend the far end.",
"The buckets leak. The audience calls it atmosphere.",
"We used to sell umbrellas in the interval.",
"A cloud has two pockets. One for peas, one for thunder.",
"Please return the thunder to percussion.",
"Mirror glass reverses your sideways thread.",
"We silvered the back of an old pantry door.",
"Two right shoes in the quick change. Both mine.",
"That smoke was the kettle. Tea downstairs at ten.",
"Bow to the other mouse. She did half the work.",
"Take the mirror down gently. We still need the door.",
"The eye rides the rail. Catch it on the brass mark.",
"Every cloud is counterweighted with cookbooks.",
"Wait for the eye to come to you.",
"The balcony can see our feet from here.",
"The little boards travel too. Watch their shadows.",
"Nobody rang the bell. We stayed for another hour.",
"Check the needle. Some seams still run backwards.",
"House lights up. There’s my dad in the third row.",
"Untie the sky from both ends, please.",
"We made this tide together, one stitch at a time.",
"A bare stage sounds enormous under small feet.",
"Fold loosely. Leave room for next year’s waves."]
const COUNTS=[2,3,3,3,4]
const TURNS=[
[0,0,0,0],[0,15,0,0],[0,-25,0,0],[32,-36,0,0],[-20,45,0,0],[45,-50,0,0],
[55,-55,40,0],[-60,45,-70,0],[68,-40,80,0],[75,0,-72,0],[-80,65,-52,0],[90,-84,60,0],
[0,25,-25,0],[-45,50,60,0],[65,-65,10,0],[35,80,-50,0],[-75,45,-90,0],[90,-90,0,0],
[0,25,-40,0],[50,-30,70,0],[-65,55,-45,0],[75,-72,20,0],[-55,80,-85,0],[90,0,-90,0],
[0,60,-60,45],[40,-75,20,85],[-55,55,-90,0],[75,-30,90,-70],[80,-80,45,-45],[90,-90,60,0]]
const BENDS=[
0,0,0,0,0,0,0,.6,-.7,.8,-.8,1.0,
.55,-.7,.9,-1,.75,1.1,0,.55,-.7,.9,-.9,1,
.75,-1,.95,-1.05,1.15,.9]
