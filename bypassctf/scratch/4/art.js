// Small device illustrations designed for the taskbar's 32 px grid.
const svgPaths=[
 // Power meter
 '<rect x="6" y="2" width="20" height="28" rx="4" fill="#e8a131"/><rect x="8" y="4" width="16" height="14" rx="2" fill="#292f32"/><path fill="#ffda68" d="M18 4l-7 8h4l-1 5 7-8h-4z"/><circle cx="16" cy="24" r="4" fill="#473c34"/><path d="m16 24 2-2" stroke="#fff2cb" stroke-width="1.6"/><circle cx="10" cy="21" r="1" fill="#fdebb0"/>',
 // Dispatch
 '<rect x="2" y="6" width="28" height="21" rx="4" fill="#4985de"/><path d="M2 9l14 10L30 9v15q0 3-3 3H5q-3 0-3-3Z" fill="#81baff"/><path d="M3 26l13-10 13 10" fill="#548ee9"/><path d="M2 9q0-3 4-3h20q4 0 4 3L17 19h-2Z" fill="#e8f5ff"/><path d="M4 8h24" stroke="white"/>',
 // Radio
 '<path d="M6 10 25 2" stroke="#d4dce4" stroke-width="2"/><rect x="3" y="9" width="26" height="20" rx="4" fill="#82b89b"/><rect x="5" y="11" width="22" height="5" rx="1" fill="#202e34"/><path d="M7 13.5h18" stroke="#d1e4b5"/><path d="M18 11v5" stroke="#ff925f" stroke-width="2"/><circle cx="11" cy="22" r="5" fill="#24453c"/><circle cx="11" cy="22" r="2.5" fill="#45685d"/><circle cx="23" cy="22" r="3.5" fill="#f5e7be"/><path d="M23 22l2-2" stroke="#1a473b" stroke-width="1.6"/>',
 // Map
 '<path d="M2 6l10-3 9 3 9-3v23l-9 3-9-3-10 3z" fill="#efdb9f"/><path d="m12 3 9 3v23l-9-3z" fill="#d6b67c"/><path d="M2 12l10-3 9 12 9-3" stroke="#eeeacf" fill="none" stroke-width="4"/><path d="M2 25l10-11 10 3 8-10" stroke="#5ca0ae" fill="none" stroke-width="3"/><path d="M20 20s-6-6-6-11a6 6 0 1 1 12 0c0 5-6 11-6 11" fill="#ed6951"/><circle cx="20" cy="9" r="2.5" fill="#ffeacd"/>',
 // Console
 '<rect x="1" y="4" width="30" height="24" rx="4" fill="#8494a3"/><rect x="2.5" y="8" width="27" height="18.5" rx="2" fill="#222731"/><path d="m7 13 5 4-5 4m8 0h8" stroke="#a7efca" stroke-width="2.2" fill="none"/><path stroke="#d8e4e7" stroke-width="1.5" d="M5 6h2m2 0h2"/>',
 // Memory
 '<path stroke="#e4d8c7" stroke-width="2" d="M9 1v30M16 1v30M23 1v30M1 9h30M1 16h30M1 23h30"/><rect x="4" y="4" width="24" height="24" rx="4" fill="#9c84ce"/><rect x="8" y="8" width="16" height="16" rx="2" fill="#4b3e72"/><path stroke="#e4d9fc" stroke-width="4" d="M11 13h4m2 0h4m-10 6h4"/><path stroke="#b39ee2" stroke-width="4" d="M17 19h4"/>',
 // Shield
 '<path d="M16 1 29 6v9q0 10-13 16Q3 25 3 15V6z" fill="#c0f1e6"/><path d="M16 4 26 8v7q0 8-10 13Q6 23 6 15V8z" fill="#37a7a6"/><path d="M16 4v24Q6 23 6 15V8z" fill="#24888b"/><path fill="none" stroke="#fff" stroke-width="2.6" d="m10 15 4 4 8-8"/>',
 // Shutdown
 '<circle cx="16" cy="16" r="14" fill="#d86450"/><path d="M16 6v10M10 10a9 9 0 1 0 12 0" stroke="#fff4ed" stroke-width="2.6" fill="none" stroke-linecap="round"/>',
 // Case folder
 '<path d="M2 7q0-3 3-3h8l4 4h10q3 0 3 3v13q0 3-3 3H5q-3 0-3-3z" fill="#cc862a"/><rect x="4" y="9" width="24" height="13" rx="2" fill="#fff0d0"/><path d="M1 14q0-2 3-2h24q3 0 3 2l-2 12q0 2-3 2H6q-3 0-3-2z" fill="#f6bf55"/><path d="M3 14h26" stroke="#ffdb88"/>',
 // Notebook
 '<rect x="5" y="2" width="23" height="28" rx="3" fill="#d5ccac"/><path d="M9 2h16q3 0 3 3v20H9z" fill="#fff4d0"/><path d="M4 7h5M4 13h5M4 19h5M4 25h5" stroke="#80919a" stroke-width="2"/><path stroke="#958669" stroke-width="1.4" d="M13 9h11M13 14h11M13 19h7"/><path d="M28 12 17 25l-1 5 5-2L32 15" fill="#d9903b"/>'
]
function icon(i){
 return '<svg class="appicon" aria-hidden="true" viewBox="0 0 32 32">'+svgPaths[i]+'</svg>'
}
const symbol=(path)=>'<svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" stroke="currentColor" fill="none" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+path+'"/></svg>'
const volume=off=>symbol('M3 9h4l5-4v14l-5-4H3z '+(off?'M16 9l6 6m0-6-6 6':'M16 8q4 4 0 8 M19 5q7 7 0 14'))
const controls={min:'M5 12h14',max:'M5 5h14v14H5z',restore:'M5 9h10v10H5zM9 9V5h10v10h-4',close:'M6 6l12 12M18 6 6 18'}

