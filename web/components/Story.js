import React from "react";

export default function Roadmap() {

    return (

        <>

            <h1 className="capitalize mb-0 pt-8 pb-2 md:text-xl lg:text-xl leading-0 tracking-tight text-center text-cloverLightGreen md:text-4xl lg:md:text-xl lg:text-xl">
                <span className="text-3xl leading-tight border-0 border-gray-300 lg:text-5xl md:text-5xl sm:text-1xl">[ Story ]</span>
            </h1>

            <div
                className="capitalize p-4 text-center text-xl text-cloverLightGreen mx-4 mb-0 sm:lg:text-xl md:text-l md:text-2xl lg:text-2xl lg:text-3xl">
                Read the tale of these mythical creatures.
            </div>

            <div className="pb-4 grid grid-cols-1 gap-4 mx-4 mt-0 sm:grid-cols-8 lg:grid-cols-12 sm:px-8 xl:px-0">


                <div className="grid-row-wrapper">

                    {/*IMG*/}
                    <div className="order-1 md:order-1 grid-item flex flex-col items-center justify-between col-span-1 lg:col-span-4 md:col-span-4 space-y-4 border-8 border-cloverBorder rounded-none rounded">
                        <img className="" src="images/web/gifs/GIF_Origin.gif"/>
                    </div>

                    {/*TEXT*/}
                    <div
                        className="order-2 md:order-2 relative flex flex-col items-center text-center justify-between col-span-1 lg:col-span-8 md:col-span-4 p-8 space-y-4 overflow-hidden bg-cloverDarkGreen bg-opacity-40 border-dashed border-8 border-cloverBorder rounded-none rounded">
                        <div className="h-full w-full flex flex-col justify-center items-center">
                            <div className="row-span-0">
                                <h1 className="mb-4 text-2xl md:text-4xl lg:text-4xl">[ The Conception ]</h1>
                            </div>
                            <div className="capitalize lg:md:text-xl lg:text-xl">
                                <p className="">
                                    Years ago, during the conception of the metaverse a divine being was born - the origin Clover.
                                    <br/><br/>
                                    Harnessing the crystal which floats about its head - it created 10,000 beings known as Clovers.
                                    <br/><br/>
                                    The origin Clover is a creature which hurts no being which does good - but contains enough power to protect if needs be.
                                </p>
                            </div>
                        </div>
                    </div>
                </div>

                {/*--RIGHT--*/}
                {/*TEXT*/}
                <div
                    className="order-4 md:order-3 relative flex flex-col items-center text-center justify-between col-span-1 lg:col-span-8 md:col-span-8 p-8 space-y-4 overflow-hidden bg-cloverDarkGreen bg-opacity-40 border-dashed border-8 border-cloverBorder rounded-none rounded">
                    <div className="h-full w-full flex flex-col justify-center items-center">
                        <div className="row-span-0">
                            {/*<h1 className="mb-4">THIS WILL BE THE TITLE</h1>*/}
                            <h1 className="mb-4 text-2xl md:text-4xl lg:text-4xl">[ The Clover ]</h1>
                        </div>

                        <div className="capitalize lg:md:text-xl lg:text-xl">
                            <p>
                                Each Clover is encoded with the ability to shape-shift into any state or being on command.
                                <br/><br/>
                                It is a distant relative of the  supernatural being known as the leprechaun. they are powerful but peaceful creatures.
                                <br/><br/>
                                However - if the Clover is found while in its  shape-shifted state
                                a single wish must be granted to the being who found it.
                            </p>
                        </div>
                    </div>
                </div>

                {/*IMG*/}
                <div className="order-3 md:order-4 flex flex-col items-center justify-between col-span-1 lg:col-span-4 md:col-span-4 px-0 py-0 space-y-4 border-8 border-cloverBorder rounded-none rounded">
                    <img className="" src="images/web/gifs/GIF_Clover_Transform.gif"/>
                </div>


                {/*IMG*/}
                <div className="order-5 md:order-5 flex flex-col items-center justify-between col-span-1 lg:col-span-4 md:col-span-4 px-0 py-0 space-y-4 border-8 border-cloverBorder rounded-none rounded">
                    <img className="" src="images/web/gifs/GIF_Anti.gif"/>
                </div>

                {/*TEXT*/}
                <div
                    className="order-6 md:order-6 relative flex flex-col items-center text-center justify-between col-span-1 lg:col-span-8 md:col-span-8 p-8 space-y-4 overflow-hidden bg-cloverDarkGreen bg-opacity-40 border-dashed border-8 border-cloverBorder rounded-none rounded">
                    <div className="h-full w-full flex flex-col justify-center items-center">
                        <div className="row-span-0">
                            <h1 className="mb-4 text-2xl md:text-4xl lg:text-4xl">[ The Anti-Clover ]</h1>
                        </div>
                        <div className="capitalize md:text-xl lg:text-xl">
                            <p>
                                When the Clovers were being created - a single one was created with corrupt data.
                                the anti-Clover discovered it did not contain the same powers its siblings held.
                                <br/><br/>
                                Out of anguish and jealousy, it set its one purpose in life to find and capture each and every Clover and use its one wish
                                to against itself - to have it's existence wiped from the face of the metaverse.
                            </p>
                        </div>
                    </div>

                </div>


                {/*--LEFT--*/}

                {/*TEXT*/}
                <div
                    className="order-8 md:order-7 relative flex flex-col items-center text-center justify-between col-span-1 lg:col-span-8 md:col-span-8 p-8 space-y-4 overflow-hidden bg-cloverDarkGreen bg-opacity-40 border-dashed border-8 border-cloverBorder rounded-none rounded">
                    <div className="h-full w-full flex flex-col justify-center items-center">

                        {/*</div>*/}
                        <div className="row-span-0">
                            <div className="row-span-0">
                                <h1 className="mb-4 text-2xl md:text-4xl lg:text-4xl">[ Planet Trefoil ]</h1>
                            </div>
                            <div className="capitalize md:text-xl lg:text-xl">
                                <p>
                                    When the Clovers were created - the origin Clover also created a home planet as a safe haven for them.
                                    <br/><br/>
                                    A trefoil - meaning 'three-leaved plant' in Latin for a graphic form composed of the outline of three overlapping rings - just like the Clover leaf.
                                    <br/><br/>
                                    The planet has endless forests, rich grasslands, and deep oceans.
                                </p>
                            </div>
                        </div>
                    </div>
                    {/*<p className="text-center ">So I started to walk into the water...</p>*/}

                </div>


                {/*IMG*/}
                <div className="order-7 md:order-8 flex flex-col items-center justify-between col-span-1 lg:col-span-4 md:col-span-4 px-0 py-0 space-y-4 border-8 border-cloverBorder rounded-none rounded">
                    <img className="" src="images/web/gifs/GIF_Planet.gif"/>
                </div>

            </div>

        </>
    )
}