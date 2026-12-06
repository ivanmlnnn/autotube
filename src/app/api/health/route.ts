import { NextResponse } from "next/server";
export const runtime = "nodejs";
export async function GET(){return NextResponse.json({ok:true,service:"ivtech-autotube",mode:"foundation",pipelineReady:false,checks:{databaseConfigured:Boolean(process.env.DATABASE_URL),cronConfigured:Boolean(process.env.CRON_SECRET),youtubeConfigured:Boolean(process.env.GOOGLE_CLIENT_ID&&process.env.GOOGLE_CLIENT_SECRET&&process.env.GOOGLE_REDIRECT_URI)}});}
